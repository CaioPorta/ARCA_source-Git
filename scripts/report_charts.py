"""Build an interactive pie-chart dashboard from a pytest-html (v4) report.

Reads the JSON blob embedded in a self-contained pytest-html report and emits a
standalone HTML page with:
  * one pie per test (status distribution, in %), plus an overall pie,
    with per-status toggles that recompute percentages live;
  * one pie per issue-bearing status (Failed / Error / Defect) showing how
    many distinct issues were hit, each toggleable to a detailed list.
  * a list of passing tests whose marked defects were not observed.

Tests carrying a ``defect`` marker execute normally (see
``tests/libs/custom_status.py``); when they fail, Defect is its own report
category: they are recovered here from the report's "Result detail" column
and counted as Defect, never lumped in with Failed or genuine Skipped.
When they pass, they count as Passed.

No third-party dependencies: parsing is stdlib, charts are inline SVG.

Usage:
    python scripts/report_charts.py PR260.html -o report_charts.html --open

Several reports can be given at once (the CI runs the suite in three
parallel partitions and aggregates them here): their tests are merged
into one dashboard, and a test present in two reports is an error —
the partitions must not overlap.
    python scripts/report_charts.py basicos.html ui.html db.html -o report_charts.html
"""

from __future__ import annotations

import argparse
import datetime as _dt
import html as _html
import json
import re
import sys
import webbrowser
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

# pytest-html embeds every phase (setup/call/teardown) separately; the test's
# real outcome is the most severe phase result.
# Defect are failures of marked tests, converted by custom_status.py;
# they rank below real failures but above a genuine skip.
SEVERITY = ["Error", "Failed", "Defect", "XPassed", "XFailed", "Rerun", "Skipped", "Passed"]
# Values of the "Result detail" column added by custom_status.pytest_html_results_table_row.
CUSTOM_STATUSES = {"Defect"}
ISSUE_STATUSES = ["Failed", "Error", "Defect"]

_JSONBLOB_RE = re.compile(r'data-jsonblob="(.*?)"\s*>', re.S)
_PARAM_RE = re.compile(r"\[[^\]]*\]")
# The custom "Result detail" cell is the only one emitted without a class attribute.
_RESULT_DETAIL_RE = re.compile(r"<td>([^<]*)</td>")
_DEFECT_REASONS_RE = re.compile(r'<td class="col-defect-reasons" data-reasons="([^"]*)"')
_ERROR_LINE_RE = re.compile(r"^E\s+(?:\x1b\[[0-9;]*m)?(.*)$")
_EXC_RE = re.compile(r"^([A-Za-z_][\w.]*(?:Error|Exception|Warning|Failure|Exit|Interrupt))\s*:\s*(.*)$")
_LOCATION_RE = re.compile(r"^(?P<file>[^\s].*?\.py):(?P<line>\d+):\s")
# "Known defect observed (DEFECT-2061 or DEFECT-2545)" wins over a bare tracker ID elsewhere.
_KNOWN_DEFECT_RE = re.compile(r"known\s+(?:defect|issue|bug)s?[^(\n]*\(([^)\n]*)\)", re.I)
_DEFECT_RE = re.compile(r"\b([A-Z][A-Z0-9]{1,9}-\d+)\b")

# Volatile fragments that would otherwise split one issue into many.
_NOISE_SUBS = [
    (re.compile(r"0x[0-9a-fA-F]{4,}"), "0x<addr>"),
    (re.compile(r"\bat\s+0x<addr>"), "at 0x<addr>"),
    (re.compile(r"\b\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}(?:[.,]\d+)?\b"), "<timestamp>"),
    (re.compile(r"\b\d{2}:\d{2}:\d{2}(?:[.,]\d+)?\b"), "<time>"),
]

MAX_DETAIL_CHARS = 800
MAX_MESSAGE_CHARS = 220


def load_report(path: Path) -> dict[str, Any]:
    raw = path.read_text(encoding="utf-8", errors="replace")
    match = _JSONBLOB_RE.search(raw)
    if not match:
        raise SystemExit(f"{path}: no pytest-html JSON blob found (needs a self-contained v4 report)")
    return json.loads(_html.unescape(match.group(1)))


def merge_reports(reports: list[dict[str, Any]]) -> dict[str, Any]:
    """Merge pytest-html reports (one per CI partition) into a single one.

    A test present in more than one report means the partitions overlap;
    that is an error naming the test, never a silent double count in the
    final report.
    """
    tests: dict[str, Any] = {}
    for report in reports:
        for nodeid, phases in report.get("tests", {}).items():
            if nodeid in tests:
                raise SystemExit(f"teste duplicado entre relatórios: {nodeid}")
            tests[nodeid] = phases
    titles = [report.get("title", "") for report in reports if report.get("title")]
    return {"title": " + ".join(titles), "tests": tests}


def _clean_log(log: str) -> str:
    # Log text is HTML-escaped twice in the blob (once by pytest-html, once by the attribute).
    return _html.unescape(log or "")


def _worst(results: list[str]) -> str:
    for status in SEVERITY:
        if status in results:
            return status
    return results[0] if results else "Unknown"


def _phase_status(phase: dict[str, Any]) -> str:
    """Return the phase outcome, un-hiding the defect marker reported as skips."""
    for cell in phase.get("resultsTableRow", []):
        m = _RESULT_DETAIL_RE.fullmatch(cell.strip())
        if m:
            detail = _html.unescape(m.group(1)).strip().title()
            if detail in CUSTOM_STATUSES:
                return detail
            break
    return phase.get("result", "Unknown")


def _defect_reasons(phase: dict[str, Any]) -> list[str]:
    for cell in phase.get("resultsTableRow", []):
        match = _DEFECT_REASONS_RE.search(cell)
        if match:
            return json.loads(_html.unescape(match.group(1)))
    return []


def _error_lines(log: str) -> list[str]:
    out = []
    for line in log.splitlines():
        m = _ERROR_LINE_RE.match(line)
        if m:
            out.append(m.group(1).strip())
    return out


def _location(log: str) -> str:
    last = ""
    for line in log.splitlines():
        m = _LOCATION_RE.match(line)
        if m:
            last = f"{m.group('file')}:{m.group('line')}"
    return last


def _normalize(text: str) -> str:
    for pattern, repl in _NOISE_SUBS:
        text = pattern.sub(repl, text)
    return " ".join(text.split())


def _known_issue(*texts: str) -> str:
    for text in texts:
        m = _KNOWN_DEFECT_RE.search(text)
        if m:
            ids = dict.fromkeys(i.upper() for i in _DEFECT_RE.findall(m.group(1)))
            if ids:
                return ", ".join(ids)
    for text in texts:
        m = _DEFECT_RE.search(text)
        if m:
            return m.group(1)
    return ""


def classify_issue(log: str) -> dict[str, str]:
    """Derive a stable (type, message) signature for a failing phase log."""
    lines = _error_lines(log)
    exc_type, message = "", ""
    for line in lines:
        m = _EXC_RE.match(line)
        if m:
            exc_type, message = m.group(1), m.group(2).strip()
            break
    if not exc_type and lines:
        message = lines[0]
        exc_type = "Failure"
    if not exc_type:
        tail = [ln.strip() for ln in log.strip().splitlines() if ln.strip()]
        message = tail[-1] if tail else "(no error output)"
        exc_type = "Unclassified"

    normalized = _normalize(message) or "(no message)"
    detail = "\n".join(lines) if lines else log.strip()
    defect = _known_issue(normalized, detail)
    if len(normalized) > MAX_MESSAGE_CHARS:
        normalized = normalized[: MAX_MESSAGE_CHARS - 3] + "..."
    if len(detail) > MAX_DETAIL_CHARS:
        detail = detail[:MAX_DETAIL_CHARS] + "\n..."
    return {
        "type": exc_type,
        "message": normalized,
        "defect": defect,
        "detail": detail,
        "location": _location(log),
    }


def build_model(report: dict[str, Any], *, group_params: bool) -> dict[str, Any]:
    tests: dict[str, Counter] = defaultdict(Counter)
    runs: dict[str, list[dict[str, Any]]] = defaultdict(list)
    overall: Counter = Counter()
    issues: dict[str, dict[str, dict[str, Any]]] = {s: {} for s in ISSUE_STATUSES}
    defects_not_observed: list[dict[str, str]] = []

    for nodeid, phases in report.get("tests", {}).items():
        statuses = [_phase_status(p) for p in phases]
        status = _worst(statuses)
        name = _PARAM_RE.sub("", nodeid).strip() if group_params else nodeid
        tests[name][status] += 1
        overall[status] += 1

        phase = next((p for p, s in zip(phases, statuses) if s == status), phases[-1])
        run = {
            "id": nodeid,
            "status": status,
            "duration": phase.get("duration", ""),
            "issue": "",
            "defect": "",
            "location": "",
        }
        runs[name].append(run)

        if status == "Passed":
            for passed_phase in phases:
                for reason in _defect_reasons(passed_phase):
                    defects_not_observed.append({"test": nodeid, "description": reason})

        if status not in ISSUE_STATUSES:
            continue
        info = classify_issue(_clean_log(phase.get("log", "")))
        run["issue"] = f"{info['type']}: {info['message']}"
        run["defect"] = info["defect"]
        run["location"] = info["location"]
        key = f"{info['type']}|{info['message']}"
        bucket = issues[status].setdefault(
            key,
            {
                "type": info["type"],
                "message": info["message"],
                "defect": info["defect"],
                "count": 0,
                "items": [],
            },
        )
        bucket["count"] += 1
        if info["defect"] and not bucket["defect"]:
            bucket["defect"] = info["defect"]
        bucket["items"].append(
            {
                "test": nodeid,
                "location": info["location"],
                "defect": info["defect"],
                "detail": info["detail"],
            }
        )

    seen_statuses = [s for s in SEVERITY if s in overall]
    seen_statuses += sorted(s for s in overall if s not in SEVERITY)

    return {
        "title": report.get("title", ""),
        "statuses": seen_statuses,
        "overall": dict(overall),
        "defects_not_observed": defects_not_observed,
        "tests": [
            {
                "name": name,
                "counts": dict(counts),
                "total": sum(counts.values()),
                "runs": runs[name],
            }
            for name, counts in sorted(tests.items())
        ],
        "issues": {
            status: sorted(groups.values(), key=lambda g: (-g["count"], g["type"], g["message"]))
            for status, groups in issues.items()
        },
    }


_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>__TITLE__</title>
<style>
  :root { color-scheme: light; }
  body { font-family: Segoe UI, Helvetica, Arial, sans-serif; margin: 24px; color: #222; background: #fafafa; }
  h1 { font-size: 22px; margin: 0 0 4px; }
  h2 { font-size: 17px; margin: 28px 0 10px; border-bottom: 1px solid #ddd; padding-bottom: 4px; }
  h2 .toggle { margin-left: 12px; font-weight: normal; vertical-align: middle; }
  .meta { color: #666; font-size: 12px; margin-bottom: 18px; }
  .toolbar { background: #fff; border: 1px solid #e2e2e2; border-radius: 6px; padding: 10px 14px; margin-bottom: 16px; }
  .toolbar label { display: inline-flex; align-items: center; gap: 6px; margin-right: 16px; font-size: 13px; cursor: pointer; }
  .swatch { width: 12px; height: 12px; border-radius: 2px; display: inline-block; }
  .grid { display: flex; flex-wrap: wrap; gap: 14px; }
  .card { background: #fff; border: 1px solid #e2e2e2; border-radius: 6px; padding: 12px; width: 340px; }
  .card.wide { width: 100%; }
  .card-title { font-size: 13px; font-weight: 600; word-break: break-all; margin-bottom: 8px; }
  .card-sub { font-size: 11px; color: #777; margin-bottom: 8px; }
  .chart-row { display: flex; align-items: center; gap: 10px; }
  .legend { font-size: 12px; flex: 1; }
  .legend div { display: flex; align-items: center; gap: 6px; margin-bottom: 3px; }
  .legend .lbl { flex: 1; word-break: break-word; }
  .empty { font-size: 12px; color: #999; font-style: italic; }
  button.toggle { font-size: 12px; border: 1px solid #ccc; background: #f4f4f4; border-radius: 4px;
                  padding: 3px 9px; cursor: pointer; }
  button.toggle:hover { background: #e8e8e8; }
  table.details { width: 100%; border-collapse: collapse; font-size: 12px; margin-top: 8px; }
  table.details th, table.details td { border: 1px solid #e6e6e6; padding: 5px 6px; text-align: left; vertical-align: top; }
  table.details th { background: #f5f5f5; }
  table.details td { word-break: break-word; }
  table.details th.sortable { cursor: pointer; user-select: none; white-space: nowrap; }
  table.details th.sortable:hover { background: #ececec; }
  table.details th .arrow { color: #aaa; font-size: 10px; margin-left: 4px; }
  table.details th.sorted .arrow { color: #333; }
  tr.norows td { text-align: center; color: #999; font-style: italic; }
  .table-tools { display: flex; align-items: center; gap: 8px; margin-top: 8px; }
  .table-tools input { flex: 1; min-width: 140px; padding: 3px 6px; border: 1px solid #ccc;
                       border-radius: 4px; font-size: 12px; }
  .table-tools .count { font-size: 11px; color: #777; white-space: nowrap; }
  pre.detail { margin: 0; white-space: pre-wrap; font-family: Consolas, monospace; font-size: 11px; color: #333; }
  .known { display: inline-block; background: #fdf1d6; border: 1px solid #e0b95c; color: #8a5d00;
           border-radius: 3px; padding: 0 5px; font-size: 11px; font-weight: 600; white-space: nowrap; }
  .known.none { background: #f2f2f2; border-color: #ddd; color: #999; font-weight: 400; }
  .pct { font-size: 10px; fill: #fff; font-weight: 600; }
</style>
</head>
<body>
<h1>__TITLE__</h1>
<div class="meta">Source: __SOURCE__ &middot; generated __GENERATED__</div>

<div class="toolbar">
  <strong style="font-size:13px;margin-right:12px;">Show status:</strong>
  <span id="status-toggles"></span>
</div>

<h2>Overall</h2>
<div class="grid" id="overall"></div>

<h2>Per test <button class="toggle" id="per-test-bulk"></button></h2>
<div class="grid" id="per-test"></div>

<h2>Issues <button class="toggle" id="issues-bulk"></button></h2>
<div class="grid" id="issues"></div>

<h2>Defects not observed</h2>
<div id="defects-not-observed"></div>

<script id="chart-data" type="application/json">__DATA__</script>
<script>
(function () {
  const DATA = JSON.parse(document.getElementById('chart-data').textContent);
  const SVG_NS = 'http://www.w3.org/2000/svg';
  const STATUS_COLORS = {
    Passed: '#2e9e4f', Failed: '#d64545', Error: '#8e2424', Skipped: '#e59320',
    Defect: '#a86b00',
    XFailed: '#9a8330', XPassed: '#b3541e', Rerun: '#8a6d3b', Unknown: '#888'
  };
  const PALETTE = ['#d64545', '#2f6fb5', '#e59320', '#7a4fb5', '#2e9e4f', '#b5652f',
                   '#3aa9a3', '#a33a7a', '#6b7a3a', '#3a4fa3', '#a3563a', '#5a5a5a'];
  const active = new Set(DATA.statuses);
  const expanded = new Set();  // test names whose detailed list stays open across re-renders
  const expandedIssues = new Set();  // issue statuses whose detailed list stays open

  const el = (tag, cls, text) => {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined) n.textContent = text;
    return n;
  };
  const statusColor = (s) => STATUS_COLORS[s] || PALETTE[0];

  // Known defect reference (e.g. DEFECT-2061) when the failure names one.
  const knownBadge = (defect) => {
    const n = el('span', 'known' + (defect ? '' : ' none'), defect || 'not referenced');
    if (defect) n.title = 'Known issue ' + defect;
    return n;
  };

  function arcPath(cx, cy, r, start, end) {
    if (end - start >= 2 * Math.PI - 1e-9) {
      return `M ${cx - r} ${cy} A ${r} ${r} 0 1 1 ${cx + r} ${cy} A ${r} ${r} 0 1 1 ${cx - r} ${cy} Z`;
    }
    const x1 = cx + r * Math.cos(start), y1 = cy + r * Math.sin(start);
    const x2 = cx + r * Math.cos(end), y2 = cy + r * Math.sin(end);
    const large = (end - start) > Math.PI ? 1 : 0;
    return `M ${cx} ${cy} L ${x1} ${y1} A ${r} ${r} 0 ${large} 1 ${x2} ${y2} Z`;
  }

  // slices: [{label, value, color, title}] -> svg + legend
  function pie(slices, size) {
    size = size || 150;
    const total = slices.reduce((a, s) => a + s.value, 0);
    const wrap = el('div', 'chart-row');
    const svg = document.createElementNS(SVG_NS, 'svg');
    svg.setAttribute('width', size);
    svg.setAttribute('height', size);
    svg.setAttribute('viewBox', `0 0 ${size} ${size}`);
    const c = size / 2, r = size / 2 - 2;

    if (!total) {
      const circle = document.createElementNS(SVG_NS, 'circle');
      circle.setAttribute('cx', c); circle.setAttribute('cy', c); circle.setAttribute('r', r);
      circle.setAttribute('fill', '#eee');
      svg.appendChild(circle);
      wrap.appendChild(svg);
      wrap.appendChild(el('div', 'empty', 'nothing to show'));
      return wrap;
    }

    let angle = -Math.PI / 2;
    slices.forEach((s) => {
      const sweep = (s.value / total) * 2 * Math.PI;
      const path = document.createElementNS(SVG_NS, 'path');
      path.setAttribute('d', arcPath(c, c, r, angle, angle + sweep));
      path.setAttribute('fill', s.color);
      path.setAttribute('stroke', '#fff');
      path.setAttribute('stroke-width', '1');
      const t = document.createElementNS(SVG_NS, 'title');
      t.textContent = `${s.title || s.label}: ${s.value} (${(s.value / total * 100).toFixed(1)}%)`;
      path.appendChild(t);
      svg.appendChild(path);

      const pct = s.value / total * 100;
      if (pct >= 6) {
        const mid = angle + sweep / 2;
        const label = document.createElementNS(SVG_NS, 'text');
        label.setAttribute('x', c + r * 0.62 * Math.cos(mid));
        label.setAttribute('y', c + r * 0.62 * Math.sin(mid) + 3);
        label.setAttribute('text-anchor', 'middle');
        label.setAttribute('class', 'pct');
        label.textContent = pct.toFixed(1) + '%';
        svg.appendChild(label);
      }
      angle += sweep;
    });

    const legend = el('div', 'legend');
    slices.forEach((s) => {
      const row = el('div');
      const sw = el('span', 'swatch');
      sw.style.background = s.color;
      row.appendChild(sw);
      row.appendChild(el('span', 'lbl', `${s.label} — ${s.value} (${(s.value / total * 100).toFixed(1)}%)`));
      legend.appendChild(row);
    });
    wrap.appendChild(svg);
    wrap.appendChild(legend);
    return wrap;
  }

  function statusSlices(counts) {
    return DATA.statuses
      .filter((s) => active.has(s) && (counts[s] || 0) > 0)
      .map((s) => ({ label: s, value: counts[s], color: statusColor(s) }));
  }

  const parseDuration = (d) => {
    if (!d) return -1;
    const s = String(d).trim();
    let m = s.match(/^([\\d.]+)\\s*ms$/i);
    if (m) return parseFloat(m[1]) / 1000;
    m = s.match(/^([\\d.]+)\\s*s(?:ec)?$/i);
    if (m) return parseFloat(m[1]);
    m = s.match(/^(\\d+):(\\d{2}):(\\d{2}(?:\\.\\d+)?)$/);
    if (m) return (+m[1]) * 3600 + (+m[2]) * 60 + parseFloat(m[3]);
    const f = parseFloat(s);
    return isNaN(f) ? -1 : f;
  };

  const tableStates = new Map();  // filter/sort kept per table across re-renders

  // columns: {label, cell(row)->node|string, text(row)->string, value(row)->number|string, sortable}
  function dataTable(stateKey, columns, rows) {
    const state = tableStates.get(stateKey) || { filter: '', sort: -1, asc: true };
    tableStates.set(stateKey, state);

    const wrap = el('div');
    const tools = el('div', 'table-tools');
    const input = el('input');
    input.type = 'search';
    input.placeholder = 'Filter rows — space-separated terms, all must match';
    input.value = state.filter;
    const count = el('span', 'count');
    const reset = el('button', 'toggle', 'Reset');
    tools.appendChild(input);
    tools.appendChild(count);
    tools.appendChild(reset);
    wrap.appendChild(tools);

    const table = el('table', 'details');
    const thead = el('thead');
    const hrow = el('tr');
    const tbody = el('tbody');
    columns.forEach((col, i) => {
      const th = el('th', col.sortable === false ? null : 'sortable');
      th.appendChild(el('span', null, col.label));
      if (col.sortable !== false) {
        th.appendChild(el('span', 'arrow', '↕'));
        th.addEventListener('click', () => {
          state.asc = state.sort === i ? !state.asc : true;
          state.sort = i;
          draw();
        });
      }
      hrow.appendChild(th);
    });
    thead.appendChild(hrow);
    table.appendChild(thead);
    table.appendChild(tbody);
    wrap.appendChild(table);

    const cellText = (col, row) => (col.text ? col.text(row) : (col.value ? String(col.value(row)) : ''));

    function updateHeaders() {
      [...hrow.children].forEach((th, i) => {
        const arrow = th.querySelector('.arrow');
        if (!arrow) return;
        const sorted = state.sort === i;
        th.classList.toggle('sorted', sorted);
        arrow.textContent = sorted ? (state.asc ? '▲' : '▼') : '↕';
      });
    }

    function draw() {
      const terms = state.filter.toLowerCase().split(/\\s+/).filter(Boolean);
      let shown = rows.filter((r) => {
        const hay = columns.map((c) => cellText(c, r)).join(' ').toLowerCase();
        return terms.every((t) => hay.includes(t));
      });
      if (state.sort >= 0) {
        const col = columns[state.sort];
        const key = (r) => (col.value ? col.value(r) : cellText(col, r));
        shown = shown.slice().sort((a, b) => {
          const x = key(a), y = key(b);
          if (typeof x === 'number' && typeof y === 'number') return x - y;
          return String(x).localeCompare(String(y), undefined, { numeric: true, sensitivity: 'base' });
        });
        if (!state.asc) shown.reverse();
      }
      updateHeaders();
      tbody.textContent = '';
      if (!shown.length) {
        const tr = el('tr', 'norows');
        const td = el('td', null, 'No row matches the filter.');
        td.colSpan = columns.length;
        tr.appendChild(td);
        tbody.appendChild(tr);
      } else {
        shown.forEach((r) => {
          const tr = el('tr');
          columns.forEach((col) => {
            const td = el('td');
            const cell = col.cell(r);
            td.appendChild(cell instanceof Node ? cell : document.createTextNode(String(cell)));
            tr.appendChild(td);
          });
          tbody.appendChild(tr);
        });
      }
      count.textContent = `${shown.length} of ${rows.length} row(s)`;
    }

    input.addEventListener('input', () => { state.filter = input.value; draw(); });
    reset.addEventListener('click', () => {
      state.filter = '';
      state.sort = -1;
      state.asc = true;
      input.value = '';
      draw();
    });
    draw();
    return wrap;
  }

  function runsTable(name, runs) {
    const rank = (s) => {
      const i = DATA.statuses.indexOf(s);
      return i < 0 ? 99 : i;
    };
    return dataTable('runs:' + name, [
      { label: 'Run', cell: (r) => r.id, text: (r) => r.id },
      {
        label: 'Status',
        cell: (r) => {
          const box = el('span');
          const sw = el('span', 'swatch');
          sw.style.background = statusColor(r.status);
          box.appendChild(sw);
          box.appendChild(el('span', null, ' ' + r.status));
          return box;
        },
        text: (r) => r.status,
        value: (r) => rank(r.status)
      },
      {
        label: 'Duration',
        cell: (r) => r.duration || '—',
        text: (r) => r.duration || '',
        value: (r) => parseDuration(r.duration)
      },
      {
        label: 'Known issue',
        cell: (r) => (r.issue ? knownBadge(r.defect) : '—'),
        text: (r) => r.defect || ''
      },
      {
        label: 'Issue',
        cell: (r) => (r.issue ? r.issue + (r.location ? `  @ ${r.location}` : '') : '—'),
        text: (r) => `${r.issue || ''} ${r.location || ''}`
      }
    ], runs.filter((r) => active.has(r.status)));
  }

  function occurrences(group) {
    const details = el('details');
    details.appendChild(el('summary', null, `${group.items.length} occurrence(s)`));
    group.items.forEach((it) => {
      const block = el('div');
      block.style.marginBottom = '6px';
      const head = el('div');
      head.appendChild(knownBadge(it.defect));
      head.appendChild(el('span', null, ' ' + it.test + (it.location ? `  @ ${it.location}` : '')));
      block.appendChild(head);
      block.appendChild(el('pre', 'detail', it.detail));
      details.appendChild(block);
    });
    return details;
  }

  function issuesTable(status, groups) {
    const rows = groups.map((g, i) => Object.assign({ idx: i }, g));
    return dataTable('issues:' + status, [
      {
        label: '#',
        cell: (g) => {
          const sw = el('span', 'swatch');
          sw.style.background = PALETTE[g.idx % PALETTE.length];
          return sw;
        },
        text: () => '',
        value: (g) => g.idx
      },
      { label: 'Type', cell: (g) => g.type, text: (g) => g.type },
      { label: 'Message', cell: (g) => g.message, text: (g) => g.message },
      { label: 'Known issue', cell: (g) => knownBadge(g.defect), text: (g) => g.defect || '' },
      { label: 'Count', cell: (g) => String(g.count), text: (g) => String(g.count), value: (g) => g.count },
      {
        label: 'Tests / details',
        sortable: false,
        cell: (g) => occurrences(g),
        text: (g) => g.items.map((it) => `${it.test} ${it.detail}`).join(' ')
      }
    ], rows);
  }

  function statusCard(name, counts, size, wide, runs) {
    const card = el('div', 'card' + (wide ? ' wide' : ''));
    card.appendChild(el('div', 'card-title', name));
    const shown = DATA.statuses.filter((s) => active.has(s)).reduce((a, s) => a + (counts[s] || 0), 0);
    const total = Object.values(counts).reduce((a, v) => a + v, 0);
    card.appendChild(el('div', 'card-sub', `${shown} of ${total} run(s) shown`));

    const chartBox = el('div');
    chartBox.appendChild(pie(statusSlices(counts), size));

    if (!runs || !runs.length) {
      card.appendChild(chartBox);
      return card;
    }

    const btn = el('button', 'toggle');
    card.appendChild(btn);
    card.appendChild(chartBox);

    const listBox = el('div');
    listBox.appendChild(runsTable(name, runs));
    card.appendChild(listBox);

    const apply = (showList) => {
      listBox.style.display = showList ? '' : 'none';
      chartBox.style.display = showList ? 'none' : '';
      card.classList.toggle('wide', showList);
      btn.textContent = showList ? 'Show pie chart' : 'Show detailed list';
    };
    apply(expanded.has(name));

    btn.addEventListener('click', () => {
      const showList = listBox.style.display === 'none';
      showList ? expanded.add(name) : expanded.delete(name);
      apply(showList);
      updateBulkButtons();
    });
    return card;
  }

  function issueCard(status, groups) {
    const card = el('div', 'card wide');
    const head = el('div', 'card-title', `${status} — ${groups.length} distinct issue(s)`);
    card.appendChild(head);

    const btn = el('button', 'toggle');
    card.appendChild(btn);

    const chartBox = el('div');
    const slices = groups.map((g, i) => ({
      label: (g.defect ? `[${g.defect}] ` : '') + `${g.type}: ${g.message}`,
      title: (g.defect ? `Known issue ${g.defect} — ` : '') + `${g.type}: ${g.message}`,
      value: g.count,
      color: PALETTE[i % PALETTE.length]
    }));
    chartBox.appendChild(pie(slices, 180));
    card.appendChild(chartBox);

    const listBox = el('div');
    listBox.appendChild(issuesTable(status, groups));
    card.appendChild(listBox);

    const apply = (showList) => {
      listBox.style.display = showList ? '' : 'none';
      chartBox.style.display = showList ? 'none' : '';
      btn.textContent = showList ? 'Show pie chart' : 'Show detailed list';
    };
    apply(expandedIssues.has(status));

    btn.addEventListener('click', () => {
      const showList = listBox.style.display === 'none';
      showList ? expandedIssues.add(status) : expandedIssues.delete(status);
      apply(showList);
      updateBulkButtons();
    });
    return card;
  }

  function renderToggles() {
    const host = document.getElementById('status-toggles');
    host.textContent = '';
    DATA.statuses.forEach((s) => {
      const label = el('label');
      const cb = el('input');
      cb.type = 'checkbox';
      cb.checked = active.has(s);
      cb.addEventListener('change', () => {
        cb.checked ? active.add(s) : active.delete(s);
        renderStatusCharts();
      });
      const sw = el('span', 'swatch');
      sw.style.background = statusColor(s);
      label.appendChild(cb);
      label.appendChild(sw);
      label.appendChild(el('span', null, `${s} (${DATA.overall[s] || 0})`));
      host.appendChild(label);
    });
  }

  function renderStatusCharts() {
    const overall = document.getElementById('overall');
    overall.textContent = '';
    overall.appendChild(statusCard('All tests', DATA.overall, 200, false));

    const host = document.getElementById('per-test');
    host.textContent = '';
    DATA.tests.forEach((t) => host.appendChild(statusCard(t.name, t.counts, 150, false, t.runs)));
  }

  function renderIssues() {
    const host = document.getElementById('issues');
    host.textContent = '';
    let any = false;
    issueStatuses().forEach((status) => {
      any = true;
      host.appendChild(issueCard(status, DATA.issues[status]));
    });
    if (!any) host.appendChild(el('div', 'empty', 'No failed or errored tests.'));
  }

  function renderDefectsNotObserved() {
    const host = document.getElementById('defects-not-observed');
    const rows = DATA.defects_not_observed;
    if (!rows.length) {
      host.appendChild(el('div', 'empty',
        'No unobserved defects recorded. Older reports may not contain defect descriptions.'));
      return;
    }
    host.appendChild(dataTable('defects-not-observed', [
      { label: 'Test', cell: (r) => r.test, text: (r) => r.test },
      { label: 'Defect description', cell: (r) => r.description, text: (r) => r.description }
    ], rows));
  }

  const issueStatuses = () => Object.keys(DATA.issues).filter((s) => DATA.issues[s].length);

  const bulkLabel = (allOpen) => (allOpen ? 'Show all pie charts' : 'Show all detailed lists');

  function updateBulkButtons() {
    const tests = DATA.tests.map((t) => t.name);
    document.getElementById('per-test-bulk').textContent =
      bulkLabel(tests.length > 0 && tests.every((n) => expanded.has(n)));
    const statuses = issueStatuses();
    document.getElementById('issues-bulk').textContent =
      bulkLabel(statuses.length > 0 && statuses.every((s) => expandedIssues.has(s)));
  }

  function bindBulkButtons() {
    document.getElementById('per-test-bulk').addEventListener('click', () => {
      const names = DATA.tests.map((t) => t.name);
      const openAll = !names.every((n) => expanded.has(n));
      expanded.clear();
      if (openAll) names.forEach((n) => expanded.add(n));
      renderStatusCharts();
      updateBulkButtons();
    });
    document.getElementById('issues-bulk').addEventListener('click', () => {
      const statuses = issueStatuses();
      const openAll = !statuses.every((s) => expandedIssues.has(s));
      expandedIssues.clear();
      if (openAll) statuses.forEach((s) => expandedIssues.add(s));
      renderIssues();
      updateBulkButtons();
    });
  }

  renderToggles();
  renderStatusCharts();
  renderIssues();
  renderDefectsNotObserved();
  bindBulkButtons();
  updateBulkButtons();
})();
</script>
</body>
</html>
"""


def render_html(model: dict[str, Any], source: Path) -> str:
    data = json.dumps(model, ensure_ascii=False).replace("</", "<\\/")
    title = model["title"] or f"Test report charts — {source.name}"
    return (
        _PAGE.replace("__DATA__", data)
        .replace("__TITLE__", _html.escape(title))
        .replace("__SOURCE__", _html.escape(str(source)))
        .replace("__GENERATED__", _dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument(
        "report",
        type=Path,
        nargs="+",
        help="self-contained pytest-html report(s); several are merged (CI partitions)",
    )
    parser.add_argument("-o", "--output", type=Path, default=None, help="output HTML (default: <report>_charts.html)")
    parser.add_argument(
        "--no-group-params",
        action="store_true",
        help="keep each parametrized run as its own test instead of grouping repeats",
    )
    parser.add_argument("--open", action="store_true", help="open the generated dashboard in a browser")
    args = parser.parse_args(argv)

    for report in args.report:
        if not report.is_file():
            raise SystemExit(f"{report}: not found")

    model = build_model(
        merge_reports([load_report(report) for report in args.report]),
        group_params=not args.no_group_params,
    )
    output = args.output or args.report[0].with_name(args.report[0].stem + "_charts.html")
    source = Path(", ".join(report.name for report in args.report))
    output.write_text(render_html(model, source), encoding="utf-8")

    total = sum(model["overall"].values())
    issues = sum(len(g) for g in model["issues"].values())
    print(f"{output}  ({len(model['tests'])} test(s), {total} run(s), {issues} distinct issue(s))")
    if args.open:
        webbrowser.open(output.resolve().as_uri())
    return 0


if __name__ == "__main__":
    sys.exit(main())
