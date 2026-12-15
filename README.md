# ARCA - Your Financial Operations Assistant
  
## Overview
  
This is a Windows application built with Python to help manage personal finances. It uses many libraries, such as Selenium, SQLite3, PyQt5, Matplotlib, OS, yfinance, threading, xlsxwriter, pandas, tkinter, BeautifulSoup, json, requests, and csv. There is still a lot to do, but the core of the app is already operational. Some planned improvements include data processing, analysis, and presentation. 

## Getting Started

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
   The launcher sets up the module path and working directory, so all asset paths (`./images`, `./sounds`) resolve correctly.
5. On first launch, create a profile (username, password, recovery email, and database storage location).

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
- **Live quotes** – prices for stocks, FIIs, and fiat/crypto fetched from Yahoo Finance / yahoo_fin and Binance.
- **Security & portability** – password-protected profiles, email-based recovery, and the ability to store the SQLite database anywhere (vault, external drive) plus manual backups.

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
│   │   │   └── VersionChecker.py                        # online version check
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
│   │   └── assets/                                      # images, sounds, chromedriver.exe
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
| `VersionChecker.py` | Backend - Online version check / update |

### Data model

Each user gets a dedicated SQLite database (`<UserPath>\<User>.db`) with tables for profiles, asset types/sectors, holdings (`Bolsa`), quotes (`Cotações`), tax records per month (`Tributação*`), brokers (`Corretoras`), banks (`Bancos`), and fiat/crypto currencies. An internal app database maps usernames to their database paths and recovery emails.

### Threading model

Long-running tasks (fetching tickers, updating quotes, computing taxes) run on background threads so the GUI stays responsive. Shared state is guarded by a `threading.Lock` (`ThreadLock`) in both `HMI.py` and `DBManager.py`.

## Building an executable

The app is packaged into a single `.exe` with PyInstaller using `ARCA.spec`:
```powershell
pyinstaller --onefile --noconsole -i .\core\logoARCA.ico core\ARCA.py
```
This produces the distributable in `dist/`, bundled with `logoARCA.ico`.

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
- **01 – Cybersecurity:** search for `DBManager` weaknesses, even if the app will run offline. (See concrete findings below.)
- **02 – Cybersecurity:** move the `EnviarEmailDeConfirmacao` email info into a `.toml`/config file, never commit it publicly.

### Crashes / hard errors
- **[HIGH] DEFECT 2 – `GetAllTickers` (`YahooFinance.py:130-137`):** uses the deprecated `DataFrame.append()`, which was **removed in pandas 2.0** and now raises `AttributeError`. Replace with `pd.concat([...])`. This is very likely the source of the reported "HTTP Error 403 / crash" on ticker fetch, since a failed call falls through to dead code paths.
- **[HIGH] DEFECT 3 – Selenium API (`YahooFinance.py:384,399,404`):** `webdriver.Chrome(chrome_options=...)`, `find_element_by_id(...)` and `find_element_by_link_text(...)` were **removed in Selenium 4** (use `Chrome(options=...)`, `find_element(By.ID, ...)`, etc.). See the "Deprecated library APIs" note below.
- **[MEDIUM] `CheckIfEmailExists` NameError (`DBManager.py:155,157`):** references an undefined variable `UserToCheck` (should be `EmailToCheck`). Whenever a matching email row exists the function raises `NameError`, is caught by the bare `except`, and **always returns `False`** — so existing emails are never detected.
- **[MEDIUM] `GetDataDB` can raise `NameError` (`DBManager.py:4128`):** on any exception it still executes `return data, cursor.description`, but `cursor` may never have been assigned → a `NameError` replaces the intended graceful error. It also swallows every DB error silently (no logging), so failures are invisible to the user.
- **[MEDIUM] `ModifyDB` fails silently (`DBManager.py:4130-4140`):** write exceptions are only logged, never raised or returned. Callers assume success even when the row was not written — dangerous for a financial ledger.

### Security issues
- **[HIGH] Plaintext passwords (`DBManager.py:105,209`):** `Senha` is stored as plain TEXT and verified with a direct equality check (`retorno[0][1] == senha`). Hash them (e.g. `bcrypt`/`argon2`) before storing; never compare plaintext.
- **[HIGH] SQL injection via table names (`DBManager.py:452`, `:4052`, `:4073`, …):** broker/asset names are concatenated directly into SQL identifiers and executed as raw strings (e.g. `'OPs¨'+ativo+'¨'+Corretora+'¨'+BolsaOuCripto`). A malicious or malformed broker name (`'; DROP TABLE ...`) can inject SQL or crash the query. Sanitize/whitelist identifiers before use.
- **[LOW] Module-level side effect (`YahooFinance.py:17-20`):** `Client("", "")` runs at import time and prints a full traceback on every launch — noisy and reveals that credentials are expected to be empty here.

### Logic / correctness bugs
- **[MEDIUM] `Thread_GetAllTickers` overwrites itself (`YahooFinance.py:113-117`):** it assigns `self.Thread_GetAllTickers = BP(...)`, replacing the *method* with an instance attribute. The second time it is called it raises `TypeError`. Also has a bare `except:pass`.
- **[MEDIUM] Fragile ticker parsing (`YahooFinance.py:138-139`):** assumes column `[0]` holds tickers and blindly does `del List_AllTickers[0]`, discarding whatever the first entry is — if it isn't a header, real data is lost.
- **[MEDIUM] Dead/incorrect fetch calls (`YahooFinance.py:175,191,234,279`):** `get_data(..., start_date=start_date)` passes the wrong keyword (the API expects `start=`), so methods 1 & 3 always throw and fall through to slower fallbacks.
- **[LOW] Unary-plus typo (`DBManager.py:4083`):** `+x[idx+14]<0` — the leading `+` is a no-op; likely meant `-x[idx+14]`. Harmless but misleading in negative-stock detection.
- **[LOW] Decimal precision too low (`Calcular.py:14`):** `ctx.prec = 10` gives only 10 significant digits, which can round large portfolio values incorrectly in a finance app — raise it (e.g. 28).
- **[MEDIUM] Silent failure sentinels (`Calcular.py:32,60`):** bare `except:` returns `'Erro'` / `-1` without logging, hiding the real cause of a failed performance/wealth calculation.

### Deprecated library APIs (will break on dependency bumps)
- **Selenium 4:** `chrome_options`, `find_element_by_*` (`YahooFinance.py`).
- **pandas ≥2.0:** `DataFrame.append()` (`YahooFinance.py:130-137`) and commented `DataFrame.append(...)` in `DBManager.py`.
- **`yahoo_fin`:** ticker helpers (`tickers_dow`, `tickers_ibovespa`, …) are fragile; the reported 403s come from Yahoo's anti-bot responses. Consider a stable data source / caching + proper error handling instead of the current retry ladder.

### Cross-cutting code-quality TODOs
- **Pervasive bare `except:` / `except:pass`** across `core/` swallow all errors (including `KeyboardInterrupt`, `SystemExit`). Replace with specific exceptions and always log.
- **Hardcoded paths & credentials:** `chromedriver.exe` path, Google-scrape URL with a fixed timestamp (`YahooFinance.py:220`), and any email/token config should be externalized, not hardcoded/committed.
- **Thread-safety:** the README claims shared state is guarded by `ThreadLock`, but `check_same_thread=False` on the SQLite connection (`DBManager.py:243`) plus scattered direct DB access means races are still possible — audit every read/write path against the lock.

> How to use this: each bullet above can become a GitHub issue/PR. Prioritize the **[HIGH]** items (pandas crash, Selenium 4, plaintext passwords, SQL injection) first.
