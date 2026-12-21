# ARCA - Your Financial Operations Assistant

## Overview

ARCA is a Windows desktop application written in Python (PyQt5) to help manage personal finances and investments, focused by now on the Brazilian market (B3 stocks/FIIs) and cryptocurrencies. It uses SQLite for local storage and libraries such as pandas, NumPy, Matplotlib, yfinance, yahoo_fin, Selenium and python-binance for market data.

## Getting Started

Requirements: **Windows** and **Python 3.11**. The dependency ranges in `requirements.txt` target Python 3.11 on Windows (wheels for cp311/win_amd64, pandas 2.x, NumPy <2, Selenium 4), so nothing needs to be compiled from source.

1. Install dependencies (see `requirements.txt` at the repo root):
   ```powershell
   pip install -r "requirements.txt"
   ```
2. Install chromedriver, available at src\chromedriver.exe
3. Install Chrome, available at src\ChromeSetup.exe
4. Run the application from the repo root:
   ```powershell
   python ARCA.py
   ```
   The launcher sets up the module path and working directory, so all asset paths (`./images`, `./sounds` under `src/assets/`) resolve correctly.
5. On first launch, create a profile (username, password, recovery email, and database storage location).

Some market-data features need internet access (quotes, ticker lists, the Modelo Cabrero analysis and buy/sell recommendations). The brapi.dev recommendations use a token entered in the app's own interface (stored locally in `~/.arca/brapi_token`).

The confirmation-email configuration lives in `~/.arca/config.toml`: on startup the app silently creates it with empty tags if missing; fill it in locally (see `config.example.toml`). While empty, email confirmation stays unavailable and logs why. The filled file must never be committed (it is gitignored as `config.toml`). The chromedriver path is the constant `src/chromedriver.exe`, and the update download link is public, so it stays in the code.

# Project Guide

ARCA is a Windows desktop application (Python) that acts as an **offline personal finance and trading assistant**. It focuses on the Brazilian market (B3 – stocks/FIIs) and cryptocurrencies, handling transaction registration, Brazilian tax computation (Day Trade vs. Swing Trade), portfolio performance, and live market quotes.

## Main functional description

This application is designed to be an assistant for your finances.
With it, you can register all your transactions offline, check the taxes you
owe (automatically separated into Swing Trades and Day Trades), and find out
which financial sector you're most exposed to.
You can also view your returns over time in a simple way, both in percentage
and nominal terms.
To assist you with your decisions, we implemented an algorithm that tracks key
market indicators and provides automated recommendations.

For added security, the app allows you to save your database file
in any folder you want. You can for example save it in a vault like
OneDrive's Vault or on removable storage such as a DVD, flash drive,
or external HDD/SSD.
Also, you can generate a backup file and save wherever you want.

To avoid losing access to your database in case you forget your password,
we ask that you inform your email, so if needed we can unlock your access by reaching
your confirmed email.

Have good trades ;)

## Features

- **Offline transaction ledger** – register stock (Bolsa) and crypto (Cripto) trades, deposits, and withdrawals.
- **Brazilian tax engine** – automatically separates *Day Trades* and *Swing Trades* and computes owed taxes/loss carry-forward per B3 rules.
- **Performance tracking** – portfolio returns over time, both nominal and percentage.
- **Market analysis** – sector exposure breakdown and market indicators.
- **Live quotes** – prices for stocks, FIIs, and fiat/crypto fetched from Yahoo Finance / yahoo_fin and Binance. The ticker list is cached locally (`~/.arca/all_tickers_cache.json`, 7-day validity) so a Yahoo 403 does not lose it.
- **Modelo Cabrero (Análise do Mercado)** – long-horizon market analysis (employment ratio vs. Ibovespa, dynamic chart with zoom/pan and show/hide toggles for curves, crossings, events, legend and grid) plus Top 10 buy/sell recommendations (TradingView monthly + calculated brapi score, >6-month horizon).
- **Navigation** – the mouse back button (button 4) triggers the Return button when it is available.
- **Security & portability** – password-protected profiles, email-based recovery, and the ability to store the SQLite database anywhere (vault, external drive) plus manual backups.

## Planned features

- **European stock trades** – make the app also useful for trades on European stock exchanges, with an initial focus on France.

## Architecture

The app follows a layered design: a PyQt5 GUI front-end, a data-access layer over SQLite, a market-data layer, and a background-threading model for non-blocking operations.

Within the GUI layer, `src/app/ui/HMI.py` defines the entry point (`graphical_thread`) and composes the main window `IHMmain` from four small mixin modules (one file per concern). This keeps the public surface unchanged while making each UI concern easy to find and maintain — see "IHMmain composition" below.

```
ARCA.py  ──▶  ui/graphical_thread.py    (entry point / main window)
                          │
                          ▼
                 ui/HMI.py: IHMmain         (global variables)
                  ├── HMI_PageNavigation    (page navigation)
                  ├── HMI_PageBuilders      (page creation)
                  ├── HMI_Events            (button/slider/event handlers)
                  └── HMI_Presentation      (display & loading updates)
                  └── HMI_X_page            (the page X manager)
                          │
        ┌─────────────────┼───────────────────────────────┐───────────────────────┐
        ▼                 ▼                               ▼                       ▼
  core/DBManager.py   core/YahooFinance.py    core/Calcular.py    core/BackgroundProcesses.py
  core/AnaliseMercadoCaio.py   core/RecomendacoesMercado.py
  (SQLite access)     (market data API)       (financial math)      (Thread + QThread pool)
```

### Core/UI decoupling via Qt signals

`core/` modules must never import or instantiate GUI widgets (e.g. `LoadingWindow`). Cross-cutting UI concerns — showing a loading window, or surfacing a message box — are routed through the `QuoteRequestBus` in `src/app/core/QuoteRequests.py`, which exposes Qt signals (`message_requested`, `loading_show`, `loading_close`). The GUI (`HMI.py`) owns the widgets and connects to those signals; core classes only emit them. This keeps `core/` free of any PyQt5 import while still driving UI feedback from background work.

For example, `DBManager.CalcularTributacao()` no longer creates a `LoadingWindow`; it emits `loading_show`, and `HMI.ShowLoading()` is responsible for creating/showing the window. The same bus already decouples `DBManager` from `YahooFinance` (see that file's docstring).

### IHMmain composition

`IHMmain` is a single `QWidget` subclass whose behaviour is split across four mixin modules in `src/app/ui/home_and_parameters/`, re-composed in `HMI.py`. The public surface (`from ui.HMI import IHMmain`) is unchanged; only the file organization differs.

| Module | Responsibility |
|------|----------------|
| `home_and_parameters/HMI_PageNavigation.py` | `CreatePage` dispatcher + navigation decisions (page transitions, confirmations) |
| `home_and_parameters/HMI_Presentation.py` | Page rendering, layout helpers, header, quote tables |
| `home_and_parameters/HMI_PageBuilders.py` | Per-page widget builders (`CreatePage0` … `CreatePage17`) |
| `home_and_parameters/HMI_Events.py` | Button/key/event handlers (input validation, file import/export) |

Only the lifecycle/state methods (`__init__`, `initialize`, `InicializacaoUsuario`) live directly in `HMI.py`; everything else is inherited from the mixins above.

### Project layout

Code lives under `src/app/`, organized into two packages: `core/` (backend business logic) and `ui/` (PyQt5 front-end). Assets live under `src/assets/`. The repo root holds only the launcher, build config, and top-level files.

```
ARCA_source-Git/
├── ARCA.py                 # Launcher: fixes sys.path + chdir into assets, then starts GUI
├── ARCA.spec               # PyInstaller build config
├── requirements.txt        # Python dependencies
├── src/
│   ├── app/
│   │   ├── core/                                        # backend business logic (package)
│   │   │   ├── DBManager.py                             # SQLite data-access layer
│   │   │   ├── YahooFinance.py                          # market-data fetching
│   │   │   ├── Calcular.py                              # financial math
│   │   │   ├── BackgroundProcesses.py                   # threading model (Thread / QThread pool)
│   │   │   ├── AnaliseMercadoCaio.py                    # Modelo Cabrero
│   │   │   ├── RecomendacoesMercado.py                  # TradingView + brapi buy/sell scores
│   │   │   ├── QuoteRequests.py                         # Qt-signal bus decoupling core from GUI
│   │   │   ├── logger_setup.py                          # logging configuration
│   │   │   ├── VersionChecker.py                        # online version check
│   │   │   └── Config.py                                # local config (~/.arca/config.toml)
│   │   ├── ui/                                          # PyQt5 front-end (package)
│   │   │   ├── HMI.py                                   # entry point + composed IHMmain window (see "IHMmain composition")
│   │   │   ├── pages.py                                 # PAGE_BY_NAME / PAGE_BY_ID registry
│   │   │   ├── graphical_thread.py                      # QApplication lifecycle / main-window runner
│   │   │   ├── home_and_parameters/                     # IHMmain mixin modules (one file per concern)
│   │   │   │   ├── HMI_PageBuilders.py                  # per-page widget builders (CreatePage0..17)
│   │   │   │   ├── HMI_Events.py                        # button/key/event handlers
│   │   │   │   ├── HMI_Presentation.py                  # page rendering, layout, header, quote tables
│   │   │   │   └── HMI_PageNavigation.py                # CreatePage dispatcher + navigation decisions
│   │   │   ├── arca/                                    # core portfolio pages by asset class
│   │   │   │   ├── HMI_PageBuilders.py                  # per-page widget builders (CreatePage*)
│   │   │   │   ├── HMI_Events.py                        # page/page-builder event handlers (OnButtonPressed, CallCreatePage)
│   │   │   │   ├── HMI_Presentation.py                  # graph/table rendering (CreateGraph*, CreateTable*)
│   │   │   │   └── HMI_ARCA_page.py                     # composition root for the HMI_ARCA helper
│   │   │   ├── desempenho/                              # performance/returns views
│   │   │   │   ├── HMI_PageBuilders.py                  # per-page widget builders (CreatePage*)
│   │   │   │   └── HMI_Desempenho_page.py               # composition root for the HMI_Desempenho helper
│   │   │   ├── mercado/                                 # market analysis views
│   │   │   │   ├── HMI_PageBuilders.py                  # per-page widget builders (CreatePage*)
│   │   │   │   └── HMI_Mercado_page.py                  # composition root for the HMI_Mercado helper
│   │   │   ├── tributacao/                              # tax calculation UI (Day Trade / Swing Trade)
│   │   │   │   ├── HMI_PageBuilders.py                  # per-page widget builders (CreatePage*)
│   │   │   │   ├── HMI_Events.py                        # tax calculation handlers (CalcularTributacao, OnButtonPressed)
│   │   │   │   ├── HMI_Presentation.py                  # table rendering / presentation helpers (CreateTable*)
│   │   │   │   └── HMI_Tributacao_page.py               # composition root for the HMI_Tributacao helper
│   │   │   ├── trades/                                  # trade registration
│   │   │   │   ├── HMI_PageBuilders.py                  # per-page widget builders (CreatePage*)
│   │   │   │   ├── HMI_Events.py                        # button/event handlers (OnButtonPressed)
│   │   │   │   └── HMI_Trades_page.py                   # composition root for the HMI_Trades helper
│   │   │   │   ├── trades_bolsa/                        # stocks (Bolsa) trades (one file per concern)
│   │   │   │   │   ├── HMI_PageBuilders.py              # per-page widget builders (CreatePage*)
│   │   │   │   │   ├── HMI_Events.py                    # button/event handlers (OnButtonPressed)
│   │   │   │   │   ├── HMI_Presentation.py              # table rendering / presentation helpers (CreateTable*)
│   │   │   │   │   └── HMI_Trades_Bolsa_page.py         # composition root for the HMI_Trades_Bolsa helper
│   │   │   │   ├── trades_criptomoedas/                 # crypto trades (one file per concern)
│   │   │   │   │   ├── HMI_PageBuilders.py              # per-page widget builders (CreatePage*)
│   │   │   │   │   ├── HMI_Events.py                    # button/event handlers (OnButtonPressed)
│   │   │   │   │   ├── HMI_Presentation.py              # table rendering / presentation helpers (CreateTable*)
│   │   │   │   │   └── HMI_Trades_Criptomoedas_page.py  # composition root for the HMI_Trades_Criptomoedas helper
│   │   │   └── popup/                                   # modal popups (loading, calendar, clock, success)
│   │   │       ├── __init__.py
│   │   │       ├── CalendarWindow.py
│   │   │       ├── LoadingWindow.py
│   │   │       ├── RelogioWindow.py
│   │   │       └── OperacaoRegistradaComSucesso.py
│   │   └── assets/                                      # images, sounds
├── tests/                  # pytest suite (unit, functional/db, functional/ui, libs, assets)
├── scripts/
│   ├── report_charts.py    # test-results dashboard generator (CI artifact)
│   └── ci_partitions.py    # CI test partitions (Testes básicos / UI completa / DB completa)
├── requirements.txt        # app + test dependencies (Python 3.11, Windows)
├── requirements-ci.txt     # minimal dependencies for GitHub Actions
├── pytest.ini              # pytest config, incl. the `defect` marker
├── .github/
│   ├── AGENTS.md           # test-writing guide / standards for this repo
│   └── workflows/tests.yml # CI: tests on PRs/pushes to main and develop
└── docs/
    ├─── Bonus                                           # Legacy: How I used to do before this app
    └─── Guia de Desenvolvimento                         # The project HMI arquichecture, some instructions about compiling
```

### Key modules

All modules below live in `src/app/core/` (backend) or `src/app/ui/` (frontend). `ARCA.py` at the root is a thin launcher.

| File | Responsibility |
|------|----------------|
| `ARCA.py` | Backend - Launcher: adds `src/app` to `sys.path`, chdir into assets, spawns the GUI thread |
| `ui/HMI.py` | Frontend - Entry point (`graphical_thread`) and composed main window (`IHMmain`). Holds only lifecycle/state; see "IHMmain composition" for the four mixins it inherits from |
| `ui/*/HMI_PageNavigation.py` | Frontend - mixin: `CreatePage` dispatcher + navigation decisions |
| `ui/*/HMI_Presentation.py` | Frontend - mixin: page rendering, layout helpers, header, quote tables |
| `ui/*/HMI_PageBuilders.py` | Frontend - mixin: per-page widget builders (`CreatePageX`) |
| `ui/*/HMI_Events.py` | Frontend - mixin: button/key/event handlers (input validation, file import/export) |
| `ui/trades/HMI_Trades_page.py` / `ui/trades/trades_bolsa/HMI_Trades_Bolsa_page.py` / `ui/trades/trades_criptomoedas/HMI_Trades_Criptomoedas_page.py` | Frontend - Trade registration, broker management, operations (buy/sell), deposits/withdrawals for stocks and crypto |
| `ui/trades/HMI_PageBuilders.py` / `ui/trades/HMI_Events.py` | Frontend - mixins: per-page widget builders (CreatePage*) and button/event handlers (OnButtonPressed) for HMI_Trades |
| `ui/tributacao/HMI_Tributacao_page.py` | Frontend - Tax calculation UI (Day Trade / Swing Trade) |
| `ui/arca/HMI_ARCA_page.py` | Frontend - Core portfolio pages by asset class (Ações, Real Estate, Caixa, Ativos Internacionais, Criptomoedas) |
| `ui.desempenho/HMI_Desempenho_page.py` | Frontend - Performance/returns views |
| `ui/mercado/HMI_Mercado_page.py` | Frontend - Market analysis views |
| `ui/popup/*` (`LoadingWindow`, `CalendarWindow`, `RelogioWindow`, `OperacaoRegistradaComSucesso`) | Frontend - Auxiliary UI / modal popups |
| `DBManager.py` | Backend - SQLite data-access layer: profile/user management, schema creation, CRUD operations |
| `YahooFinance.py` | Backend - Market-data fetching (yfinance, yahoo_fin, selenium+B3, Binance) |
| `Calcular.py` | Backend - Financial math: portfolio value (`Patrimonio`) and yield (`Rendimento`) |
| `BackgroundProcesses.py` | Backend - Threading helpers – `BackgroundProcess` (threading.Thread) and `WorkerThread` (QThread). Emits `QuoteRequestBus` signals for UI feedback instead of touching GUI widgets directly |
| `QuoteRequests.py` | Backend - `QuoteRequestBus`: Qt signals that decouple `core/` from the GUI (`message_requested`, `loading_show`, `loading_close`) |
| `AnaliseMercadoCaio.py` | Backend - Modelo Cabrero: Ipeadata CAGED/Ibovespa collection, ratio/derivative/variation series, lag + moving-average scan, weighted z-scores, local CSV cache. No GUI imports |
| `RecomendacoesMercado.py` | Backend - Buy/neutral/sell scores per source (TradingView monthly scanner, calculated brapi score), >6-month horizon |
| `VersionChecker.py` | Backend - Online version check / update |
| `Config.py` | Backend - Local configuration from `~/.arca/config.toml` (confirmation email); created silently with empty tags on startup if missing |

### Data model

Each user gets a dedicated SQLite database (`<UserPath>\<User>.db`) with tables for profiles, asset types/sectors, holdings (`Bolsa`), quotes (`Cotações`), tax records per month (`Tributação*`), brokers (`Corretoras`), banks (`Bancos`), and fiat/crypto currencies. An internal app database maps usernames to their database paths and recovery emails.

### Threading model

Long-running tasks (fetching tickers, updating quotes, computing taxes) run on background threads so the GUI stays responsive. All SQLite access through `DBManager` is serialized by its reentrant `ThreadLock` (`threading.RLock`): single statements (`GetDataDB`/`ModifyDB`), connection-slot switches (`ConnectToDB`/`Disconnect`) and compound sequences that switch databases or read-then-write (login, profile creation/deletion, quote updates, tax-table overwrite) hold the lock for the whole sequence, so a background thread cannot have the active connection swapped or closed under it. The few direct `sqlite3.connect` calls outside `DBManager` (updating `Users.db` path, reading an imported `.db`) either run under the same lock or touch a separate file. `check_same_thread=False` remains necessary because the shared connection is used from background threads; the lock is what makes that safe.

## Building an executable

The app is packaged into a single `.exe` with PyInstaller using `ARCA.spec`:
```powershell
pyinstaller --onefile --noconsole -i .\core\logoARCA.ico core\ARCA.py
```
This produces the distributable in `dist/`, bundled with `logoARCA.ico`.

Alternatively, building from the spec file at the repo root (entry point `ARCA.py`, assets from `src/assets/`, icon `logoARCA.ico`, no console window):
```powershell
pyinstaller ARCA.spec
```

## Tests & CI

The pytest suite lives in `tests/` (`unit/`, `functional/db/`, `functional/ui/`, shared helpers in `libs/`, fixtures/assets in `assets/`). `requirements.txt` already includes the test dependencies (pytest, pytest-qt, pytest-html, pytest-timeout), so after installing it:

```powershell
python -m pytest tests -v
```

Test-writing standards for this repo (deterministic tests with no `if` branching inside a test, strict Action -> Result alternation, real HMI instead of mocks where possible, Test Plan -> Test Case -> Python Test template) are documented in [`.github/AGENTS.md`](.github/AGENTS.md).

Known app defects found by tests are marked with `@pytest.mark.defect("DEFECT-TODO: ...")`: the test still executes; if it fails it is reported in a **Defect** category (separate from Failed and Skipped, without turning CI red), and if it passes it is reported as Passed. Defect numbers are assigned by the maintainer only.

GitHub Actions (`.github/workflows/tests.yml`) runs the suite on Windows with Python 3.11 for pull requests and pushes targeting `main` or `develop`, installing `requirements-ci.txt`, in three parallel partitions defined in `scripts/ci_partitions.py`: **Testes básicos** (the files listed in `TESTES_BASICOS`, required check on `develop`), **Testes de UI completa** and **Testes de DB completa**, plus a final aggregated report. Each run publishes a `test-results` artifact with the HTML report, the `scripts/report_charts.py` dashboard and the full test log.

## Development resources

The `Guia de Desenvolvimento` folder contains developer notes, sequence diagrams (`Sequencial Diagram.drawio`), DB/HMI maps (PDFs), and screenshot references. 

## Versioning
Beta A.B.C.D.E.F
A: Mercado
B: Desempenho
C: Bolsa
D: Cripto
E: ARCA
F: Tributação

## TODOs & Known Bugs (code analysis)

The list below is my own static review of the source. Items are grouped by file and tagged with severity. Where possible, the exact location and root cause are given so they can be turned into real issues/PRs.

### Existing tracker items
- **03 – Functional CRUD tests for the trade tables:** in progress — Bolsa (#78) and Cripto (#81) Python tests implement the full create/edit/delete cycle with precise numbers, including specific real-world sequences in the Testes básicos partition; this item closes when both merge.
- **01 – Cybersecurity:** search for `DBManager` weaknesses, even if the app will run offline. (See concrete findings below.)
- **02 – Cybersecurity:** encontrar solução pro e-mail de recuperação de senha.

### Crashes / hard errors
- **[MEDIUM] `ModifyDB` failure ignored by most callers:** `ModifyDB` itself logs the error and returns `False` (and `ChangePassword`/`ChangeEmail` propagate it), but most internal callers still ignore the return value and report success even when the row was not written — dangerous for a financial ledger. Propagating it through every caller (trades, renames, deletes) remains to be done.

#### Crash risks found by code analysis (2026-12-21, not fixed yet)

Static review of `src/app/core/` (plus spot checks in the UI), each item
with the context that triggers it. Reproduction tests live in
`tests/unit/test_crash_risks_core.py` and **fail on purpose** until each
case is fixed or marked as a known defect by the maintainer (no `defect`
marker was applied automatically). Nothing below was fixed in the same
change that added the tests.

- **[HIGH] Day trade parcial (`DBManager.SepararDTeST`):** same-day buy
  larger than the sell (e.g. buy 10 in the morning, sell 5 in the
  afternoon) hits `logger.debug(f"{Split}")` — `Split` does not exist,
  `NameError`. `AddOperacao_Bolsa` catches it and returns `False`, but
  the operation was already inserted in Bruto/ST, leaving partial state.
- **[HIGH] Crypto volume with a coin in only one broker
  (`DBManager.GetDataForCriptomoedas` and the `GetDataLabels…` /
  `GetDetailedDataForCriptomoedas…` siblings):** the `except` handler
  logs an undefined `corretora` variable, so the expected "coin not in
  this broker" path raises `NameError` instead of skipping the broker.
  Context: two crypto brokers, BTC held in only one, ARCA page.
- **[HIGH] Crypto withdrawal with no prior stock
  (`DBManager.CalcularCelsAutomatizadas_CriptoRefinado`, `Saque`):**
  cost recalculation divides by the previous stock; a first operation
  that is a withdrawal (or a repeated withdrawal after emptying the
  stock) raises `ZeroDivisionError`. The Bruto row is already saved and
  the Refinado was already dropped/recreated when it blows up.
- **[MEDIUM] Tax tables with different month counts
  (`DBManager.GetAllTributacoes`):** combining Bolsa + Cripto sums the
  tables row by row by index; if crypto started later (fewer months),
  `IndexError`. Context: combined ST/DT tax page.
- **[MEDIUM] Empty `Perfil` row (`DBManager.GoodPassword`,
  `GetTaxaB3Per`, `GetMesesDeReserva`, `GetGastoMensal`):** a truncated
  or imported user DB whose `Perfil` table exists but has no row raises
  `IndexError` at login / when reading profile values, instead of
  refusing the login or using defaults.
- **[MEDIUM] Renaming/updating a missing entity (`DBManager`
  `RenameCorretora`, `RenameBanco`, `UpdateContaCorrente`,
  `UpdateContaCorrente_Banco`, `UpdateContaCorrente_Cripto`):** the
  local `GetRowId` helpers do `retorno[0][0]` with no empty check;
  stale screen or double click after deletion raises `IndexError`.
  `RenameAtivo`/`DeleteCorretora` already catch this.
- **[MEDIUM] Missing Refinado table
  (`DBManager.GetAllAtivosPorCorretora_Cripto`):** `description` is
  `None` when the table does not exist and `list(map(..., description))`
  raises `TypeError`. Context: newly created or removed crypto broker
  on the Registros page. (`GetAtivos` already guards this.)
- **[MEDIUM] Empty Refinado with cost columns
  (`DBManager.GetTotalInvestidoEmCorretora`, Cripto):** after deleting
  all operations the Refinado keeps `CustoDe¨…` columns but no rows;
  `conteudo[-1]` raises `IndexError` in the Rendimento calculation.
- **[MEDIUM] Invalid edit partially written
  (`DBManager.AlterOperacao` / `AlterOperacao_Cripto`):** no validation
  or transaction; an invalid quantity/price/date raises after the
  earlier `UPDATE`s (date, type, …) were already committed one by one,
  leaving a half-edited operation.
- **[MEDIUM] Same-currency crypto quote
  (`YahooFinance.GetCotacaoCripto`):** `coin == currency` (e.g. BRL in
  BRL) never assigns `CotacaoUSD`, raising `UnboundLocalError` on
  return. Related: an invalid `date` raises `ValueError` from
  `strptime` outside the guarded block in the specific-date helper,
  and non-`ConnectionError`/`Timeout` request failures (redirects,
  invalid URL) are not caught by the connectivity probe.
- **[LOW] Hand-edited local config (`Config.configuracao_email`):**
  `port = "abc"` (or a list) in `~/.arca/config.toml` raises
  `ValueError`/`TypeError` instead of disabling the confirmation
  e-mail with a clear log, like the other invalid-config paths.
- **[LOW] Short/corrupt market history (`AnaliseMercadoCaio.analisar`,
  `z_ponderado`, `correlacao_ponderada`, `_serie_ipeadata`):** a
  truncated cache or partial Ipeadata response (< ~13 months) makes
  every correlation NaN and `max()` over the empty filter raises
  `ValueError`; an all-NaN series or all-zero weights (documented
  `peso = 0` events covering the whole period) raise
  `ZeroDivisionError` in `np.average`; an unparseable `VALDATA`
  escapes as a pandas `ValueError` instead of `ErroColetaDados`.
- **[LOW] Malformed external payloads (`RecomendacoesMercado`
  `normalizar_tradingview` / `normalizar_brapi`):** a non-numeric
  score or close (internal TradingView scanner / brapi format change)
  raises `ValueError` and loses the whole source instead of skipping
  the bad record. `coletar_todas` contains it per source, so the page
  survives with an error note.
- **[LOW] Short version strings (`VersionChecker.HigherVersion`):**
  fewer than 6 numeric groups (online version format changed or
  truncated) raises `IndexError`; comparison is also lexicographic
  (`"9" > "10"`), so two-digit components compare wrong. Contained by
  `CheckVersion`'s handler, so it only disables the update notice.
- **[LOW, not covered by a test] UI numeric fields:** several page
  builders do `float(self.HMI.TextBox_Msg2.text())` on a field that can
  contain `"Erro"` (from `Calcular.Rendimento`) or be empty, which
  would raise `ValueError` while building the page; the Excel
  import/export and `VersionChecker.UpdateVersion` download loop
  (waits forever for a valid zip, no timeout/abort) deserve the same
  treatment in a UI-focused pass.

### Security issues
- **[HIGH] Plaintext passwords (`DBManager.py:105,209`):** `Senha` is stored as plain TEXT and verified with a direct equality check (`retorno[0][1] == senha`). Hash them (e.g. `bcrypt`/`argon2`) before storing; never compare plaintext.
- **[HIGH] SQL injection via table names (`DBManager.py:452`, `:4052`, `:4073`, …):** broker/asset names are concatenated directly into SQL identifiers and executed as raw strings (e.g. `'OPs¨'+ativo+'¨'+Corretora+'¨'+BolsaOuCripto`). A malicious or malformed broker name (`'; DROP TABLE ...`) can inject SQL or crash the query. Sanitize/whitelist identifiers before use.
- ~~**[LOW] Module-level side effect (`YahooFinance.py`):** Binance `Client("", "")` at import time.~~ Fixed: the client is created lazily on first use (`get_binance_client()`), with a 5s timeout; failure logs a warning and returns `None`.

### Fragile external data sources
- ~~**`yahoo_fin` ticker helpers** (`tickers_dow`, `tickers_ibovespa`, …) fragile / 403 anti-bot responses.~~ Mitigated with a local cache (`~/.arca/all_tickers_cache.json`, 7-day validity): a fresh cache skips the network, each source is isolated (one 403 does not lose the others), partial success merges with the previous cache without renewing its validity, total failure falls back to the stale cache, and with no cache the ticker list already stored in the database is preserved instead of being overwritten empty. The helpers themselves remain the source when the cache expires.

### Cross-cutting code-quality TODOs
- **Bare `except:` remaining in `YahooFinance.py`** (20 occurrences) swallow all errors (including `KeyboardInterrupt`, `SystemExit`); `DBManager.py` and `VersionChecker.py` were converted to specific exceptions with logging. Replace the YahooFinance ones with specific exceptions and always log.
