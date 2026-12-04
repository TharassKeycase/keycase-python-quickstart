# Keycase Python Quickstart

A keyword-driven test automation framework for CRM Demo applications, built with Python, Playwright, and the Keycase Agent SDK.

## Overview

This project connects to a Keycase server via WebSocket and executes keyword-driven tests. Keywords are reusable test actions that can be orchestrated from the Keycase platform.

## Features

- **Keyword-driven testing** - Define reusable test keywords
- **Keycase Agent integration** - WebSocket communication with Keycase server
- **Hot reload** - Edit keywords and they auto-reload without restart
- **Auto-reconnect** - Automatically reconnects if connection is lost
- **Page Object Model** - Clean separation of page interactions
- **Multiple browser support** - Chromium, Firefox, WebKit

## Project Structure

```
keycase-python-quickstart/
├── config/
│   └── config.py                 # Configuration management (env, browser, test settings)
├── keywords/
│   ├── __init__.py               # Public keyword exports
│   ├── pre_condition.py          # Setup keywords (Open Browser, Log In, Log Out, etc.)
│   └── customers.py              # Customer management keywords (Add Customer, Delete Customer)
├── pages/
│   ├── __init__.py
│   ├── base_page.py              # Base page with 27+ reusable methods
│   ├── auth/
│   │   └── login_page.py         # Login page object
│   ├── components/
│   │   ├── navbar.py             # Navigation bar component
│   │   └── sidebar.py            # Sidebar component
│   ├── customer/
│   │   └── customer_page.py      # Customer CRUD page object
│   ├── dashboard/
│   │   └── dashboard_page.py     # Dashboard page object
│   └── settings/
│       └── settings_page.py      # Settings page object
├── scripts/
│   ├── run_keycase_websocket.py              # Basic WebSocket agent
│   ├── run_keycase_websocket_with_reload.py  # WebSocket agent with hot reload
│   ├── run_local.py                          # Local execution from JSON
│   └── run_with_reload.py                    # Local execution with hot reload
├── tests/
│   ├── conftest.py               # Pytest fixtures and session setup
│   ├── test_cases/
│   │   └── test_keywords.py      # Keyword integration tests
│   └── test_data/                # Sample execution plans (JSON)
├── utils/
│   ├── __init__.py
│   ├── helpers.py                # Helper functions (safe_int, safe_float)
│   ├── hot_reload.py             # File watcher for auto-reload
│   └── test_storage.py           # Thread-safe browser session storage
├── .env.example                  # Environment template
├── .gitignore                    # Git ignore patterns
├── LICENSE                       # MIT License
├── pyproject.toml                # Tool configs (mypy, black, ruff)
├── pytest.ini                    # Pytest configuration
├── README.md                     # This file
└── requirements.txt              # Python dependencies
```

## Setup

### 1. Install Python 3.10 or newer

Any Python 3.10 or newer works. If you already have one, skip this step.

**macOS:**
```bash
brew install python@3.13
```

**Windows:**
```powershell
# Download from python.org or use winget
winget install Python.Python.3.13
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install python3 python3-venv
```

### 2. Clone and setup virtual environment

```bash
git clone <repository-url>
cd keycase-python-quickstart
```

**Verify Python version first:**

```bash
# macOS / Linux
python3 --version

# Windows
python --version
```

> Make sure it shows `Python 3.10` or newer before proceeding.

**macOS / Linux:**
```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate
```

**Windows (Command Prompt):**
```cmd
# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate.bat
```

**Windows (PowerShell):**
```powershell
# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\Activate.ps1
```

> **Tip:** You'll know the virtual environment is active when you see `(venv)` at the beginning of your terminal prompt.

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Playwright browsers

```bash
playwright install
```

### 5. Configure environment

**macOS / Linux:**
```bash
cp .env.example .env
```

**Windows (Command Prompt):**
```cmd
copy .env.example .env
```

**Windows (PowerShell):**
```powershell
Copy-Item .env.example .env
```

Edit `.env` with your configuration:

```env
# Required - Keycase Agent SDK Configuration
HTTP_URL=http://localhost:3000/api    # Keycase API endpoint
AGENT_TOKEN=agt_your_token_here       # Your agent token (starts with agt_)
AGENT_NAME=my-automation-agent        # Unique agent name in your organization

# Optional Agent Configuration
# AGENT_VERSION=1.0.0
# AGENT_CAPABILITIES=browser,playwright
# AGENT_TAGS=automation,testing

# Browser: true = no browser window (CI, servers); default false = visible
# HEADLESS=false
```

> **Note:** The WebSocket URL and Agent ID are now obtained automatically from the authentication response. You only need to provide the `AGENT_TOKEN` from the Keycase platform.

## Running the Agent

Start the Keycase WebSocket agent:

```bash
python scripts/run_keycase_websocket_with_reload.py
```

You'll see:

```
======================================================================
   KEYCASE WEBSOCKET AGENT - ADVANCED MODE
======================================================================
   Features:
      - Hot reload - Edit keywords and they auto-reload
      - Auto-reconnect - Automatically reconnects if disconnected
      - Real-time monitoring - See all keyword changes instantly
======================================================================
   Commands:
      - Ctrl+C - Stop the agent
======================================================================

Loading keywords...
Loaded 14 keywords: ['Open Browser', 'Log In', 'Reset Test Data', 'Log Out', ...]
Watching: keywords, pages, utils
Connecting to Keycase WebSocket...
```

The agent will:
1. Connect to the Keycase server
2. Register available keywords
3. Wait for test execution commands
4. Execute keywords as requested

## Watching a Run Live (Docker)

Run the agent in a Docker container with its own virtual screen, and watch the
browser in your web browser while a run executes. The browser opens on the
container's screen, not on your desktop. Works on macOS (Intel and Apple
Silicon), Windows and Linux with Docker installed.

**1. Build the image** (once, and again when `requirements.txt` changes):

```bash
docker build -f docker/live-view/Dockerfile -t keycase-quickstart-live .
```

**2. Start the agent:**

```bash
docker run --rm -it --init --shm-size=1g \
  -p 127.0.0.1:7900:7900 \
  -v "$PWD":/app \
  -e AGENT_NAME=docker-live-view \
  keycase-quickstart-live
```

- `-v "$PWD":/app` uses this folder as is: keyword changes apply without
  rebuilding, and your `.env` is read from here (it is never copied into the image)
- `-e AGENT_NAME=...` shows this agent under its own name in Keycase
- `-p 127.0.0.1:7900:7900` makes the viewer reachable from your own computer only
- `--shm-size=1g` gives Chromium enough shared memory

**3. Watch:** open
[http://localhost:7900/vnc.html?autoconnect=1&resize=scale](http://localhost:7900/vnc.html?autoconnect=1&resize=scale),
then start a run in Keycase. If another agent with the same token is running on
your computer, stop it (or choose `docker-live-view` for the run) so the run goes
to the container.

Options (add as `-e NAME=value` to `docker run`):

| Variable | Default | Description |
|----------|---------|-------------|
| `VNC_INTERACTIVE` | `0` | `1` lets you click and type in the browser (e.g. to debug); view-only otherwise |
| `SCREEN` | `1920x1080x24` | Size of the virtual screen (matches the browser viewport) |
| `AGENT_SCRIPT` | `scripts/run_keycase_websocket.py` | Script to start; e.g. `scripts/run_keycase_websocket_with_reload.py` |
| `KEYCASE_HOST_PORTS` | (none) | Ports of your computer to reach as `localhost` inside the container, e.g. `3000 3001` |

To stop: `Ctrl+C`, or `docker stop` from another terminal if it does not exit.

**Against a Keycase server on your computer** (development): put the settings in a
separate `.env.docker-local` (ignored by git), so `.env` keeps pointing at your
hosted Keycase:

```
HTTP_URL=http://localhost:3000/api
AGENT_TOKEN=agt_...              # a token from your local Keycase
AGENT_NAME=docker-live-view-local
KEYCASE_HOST_PORTS=3000 3001     # web app and websocket server on your computer
```

```bash
docker run --rm -it --init --shm-size=1g -p 127.0.0.1:7900:7900 \
  -v "$PWD":/app --env-file .env.docker-local keycase-quickstart-live
```

The local web app must hand agents the local websocket address
(`WS_URL=ws://localhost:3001` in its `.env`). Live view in Keycase needs SDK
0.2.0b4 or newer.

## Running in the Cloud (Demo Agent)

The same image runs as an always-on agent in the cloud, for example for demos. The
agent only connects out to Keycase, so it needs **no public URL or open port**:
*Watch live* in Keycase streams the browser through Keycase itself.

The steps below use [Railway](https://railway.app); any platform that runs a
Dockerfile works the same way (Fly.io, a VM, AWS ECS).

**1. Create an agent token** in Keycase (the Keycase you will demo on) just for this
agent, e.g. named "cloud demo", so you can revoke it without affecting your other
agents.

**2. Create the service:** in Railway, *New Project* → *Deploy from GitHub repo* →
this repository.

**3. Set the variables** of the service:

| Variable | Value |
|----------|-------|
| `RAILWAY_DOCKERFILE_PATH` | `docker/live-view/Dockerfile` (tells Railway which Dockerfile to build) |
| `HTTP_URL` | Your Keycase API, e.g. `https://your-company.keycase.app/api` |
| `AGENT_TOKEN` | The token from step 1 |
| `AGENT_NAME` | `cloud-demo` (how the agent shows up in Keycase) |

**4. Leave networking off:** do not generate a public domain. Give the service about
**2 GB of memory**; Chromium needs it.

**5. Deploy.** When the log shows the agent connected, `cloud-demo` is online in
Keycase's agent list: choose it in the Run dialog and use *Watch live* to show the
browser.

Good to know:

- **Test data and logins** belong in a Keycase environment (sensitive variables), not
  in the image or the service variables. The image never contains your `.env`.
- **Keyword changes** need a new deploy: Railway rebuilds when you push to the
  branch it watches.
- **For a smooth demo** on a small cloud machine, set `delay_ms` (500–1000) on the
  first *Open Browser* step.
- **Between demos** you can stop the service to save costs; it is back online about a
  minute after you start it again. Check it is online before a demo.
- **Shared memory:** cloud platforms do not offer `docker run --shm-size`; the
  keywords start Chromium with `--disable-dev-shm-usage`, so it runs without it.

On your own server, the equivalent of the steps above is:

```bash
docker build -f docker/live-view/Dockerfile -t keycase-quickstart-live .
docker run -d --restart unless-stopped --init --shm-size=1g \
  -e HTTP_URL=https://your-company.keycase.app/api \
  -e AGENT_TOKEN=agt_... -e AGENT_NAME=cloud-demo \
  keycase-quickstart-live
```

## Running in CI (GitHub Actions)

`.github/workflows/keycase.yml` runs your Keycase tests in GitHub Actions. The job
starts this repository's agent itself (as `github-ci`), runs a plan on it with the
[Keycase CLI](https://www.npmjs.com/package/@keycase/cli), shows the results in
GitHub and fails when tests fail. No agent has to be running anywhere else: when the
job ends, the agent stops.

Keycase and the application you test must be reachable from the internet (a
GitHub runner cannot reach your own computer).

**1. Two tokens in Keycase**

- **Agent token:** *Agents* > *Connect an agent*, name `github-ci`, choose the
  project, *Create token*. Copy the token (you do not start the agent yourself).
- **CI token:** in the project, *Executions* > *Pipelines*, a token with *Start
  runs* and *Read results*.

**2. Repository settings** (*Settings* > *Secrets and variables* > *Actions*)

| Kind | Name | Value |
|------|------|-------|
| Secret | `KEYCASE_AGENT_TOKEN` | The agent token |
| Secret | `KEYCASE_CI_TOKEN` | The CI token |
| Variable | `KEYCASE_URL` | Your organisation's address, e.g. `https://your-company.keycase.app` (without `/api`) |
| Variable | `KEYCASE_PROJECT` | The project id (address bar: `/projects/<id>`) |
| Variable | `KEYCASE_PLAN` | The plan to run: name or id |
| Variable | `KEYCASE_ENV` | The environment: name or id (optional) |

**3. Run it:** *Actions* > *Keycase tests* > *Run workflow* (you can choose another
plan or environment there). It also runs when keyword code on `main` changes. While
it runs, `github-ci` is online in Keycase's agent list and the run shows the GitHub
build (branch, commit, link).

| Problem | Cause |
|---------|-------|
| "Missing repository settings" | A secret or variable from step 2 is not set |
| No agent available after 3 minutes | The agent did not connect: see the *Agent log* step (address, token, or a token for another project) |
| Exit code 3, unknown plan or environment | The name does not match exactly; use the id |
| Agent name refused (409) | Another agent named `github-ci` uses a different token: delete it in Keycase or change `AGENT_NAME` in the workflow |

## Available Keywords

### Pre-condition Keywords

| Keyword | Parameters | Description |
|---------|------------|-------------|
| `Open Browser` | `url`, `browser`, `delay_ms` | Configure browser and target URL. `delay_ms` (default `0`) slows the run for demos: it pauses before each action and types text visibly; 500–1000 works well. The browser runs without a window when `HEADLESS=true` is set (CI) |
| `Log In` | `username`, `password`, `persist`, `strategy` | Login to the application |
| `Verify Login Fails` | `username`, `password`, `expected_message` | Expect a login to be rejected (wrong credentials or a field rule like minimum length) |
| `Log Out` | - | Log out of the application |
| `Reset Test Data` | - | Reset application data |
| `Get Current Page` | - | Get current page instance |
| `Close Browser` | - | Close browser session |

### Customer Keywords

| Keyword | Parameters | Description |
|---------|------------|-------------|
| `Add Customer` | `name`, `email`, `address`, `city`, `country`, `phone` | Create a new customer |
| `Search Customers` | `query` | Search customers by name, email, city, or address |
| `Delete Customer` | `id` | Delete customer by ID |
| `Verify Customer Field Error` | `field`, `expected_message`, `value` | Open the Add Customer form, type `value` into `field` (empty = test a required field), submit, and check the message |

### Order Keywords

| Keyword | Parameters | Description |
|---------|------------|-------------|
| `Add Order` | `customer_id`, `product_name`, `quantity` | Create an order with one product; returns `order_id` and `total` |
| `Search Orders` | `query`, `verify` | Search orders by order ID, customer name, or email; `verify` optionally asserts the match count (`zero`, `exactlyOne`, `atLeastOne`, `moreThanOne`) |
| `Verify Order` | `order_id`, `expected_customer_id`, `expected_total` | Check an order's customer and/or total (empty values are not checked) |
| `Delete Order` | `order_id` | Delete order by ID |

### Dashboard Keywords

| Keyword | Parameters | Description |
|---------|------------|-------------|
| `Verify Dashboard Counts` | `customers`, `orders`, `products`, `users` | Check dashboard tile counts. Each value: empty (not checked), exact (`20`), or a change since the previous check in the run (`+1`, `-1`) |

## Generated Test Data

Any keyword parameter can use generated values instead of fixed data, so every run creates fresh records. Write them like Keycase environment variables, with a `$`:

| Value | Example result |
|-------|----------------|
| `{{$randomEmail}}` | `milan.de.boer.oyhzrmrj@example.com` (never repeats) |
| `{{$randomName}}` / `{{$randomFirstName}}` / `{{$randomLastName}}` | `Milan de Boer` / `Milan` / `de Boer` |
| `{{$randomPhone}}` | `+31631879777` |
| `{{$randomAddress}}` | `46 Main Street` |
| `{{$randomCity}}` / `{{$randomCountry}}` | `Utrecht` / `Netherlands` |
| `{{$uniqueId}}` | `oyhzrmrj`, e.g. inside text: `jane.{{$uniqueId}}@acme.com` |
| `{{$timestamp}}` / `{{$today}}` | `1795870060` / `2026-11-28` |

- `{{baseUrl}}` (no `$`) stays a Keycase environment variable; `{{$...}}` is generated by the agent.
- Within one step the values belong together: `{{$randomName}}` and `{{$randomEmail}}` describe the same person.
- The values actually used are shown with each step in the Keycase run results (configured `{{$randomEmail}}` → used `milan.de.boer.oyhzrmrj@example.com`), and printed in the agent log, so a failed run can be repeated with the same data.
- `Add Customer` returns the `email` and `name` it used, so later steps (e.g. `Search Customers`) can connect to them.

How it works: `utils/dynamic_values.py` registers a value resolver
(`@ValueResolver` in the Keycase SDK) from the run scripts with
`install_generated_values()`. It runs just before every keyword, so keywords
need no decorator and receive ready-to-use values. Changes to
`utils/dynamic_values.py` itself take effect after restarting the agent.

## Hot Reload

The agent watches for file changes in:
- `keywords/` - Keyword definitions
- `pages/` - Page objects
- `utils/` - Utility functions

When you save a file, keywords automatically reload without restarting the agent.

## Creating New Keywords

1. Create or edit a file in `keywords/`
2. Import the decorator: `from keycase_agent.decorators import keyword`
3. Define your keyword:

```python
from keycase_agent.decorators import keyword
from keywords.pre_condition import ensure_browser_session
from utils.test_storage import get_browser_config

@keyword("MyNewKeyword")
def my_new_keyword(param1: str, param2: str) -> None:
    """Description of what this keyword does."""
    page = ensure_browser_session()
    config = get_browser_config()

    # Your automation logic here
    page.goto(f"{config['base_url']}/some-path")
    page.fill("#input", param1)
    page.click("#button")
```

4. Save the file - the keyword will auto-register

## Creating Page Objects

1. Create a new file in `pages/`
2. Inherit from `BasePage`:

```python
from pages.base_page import BasePage
from playwright.sync_api import Page

class MyPage(BasePage):
    def __init__(self, page: Page, base_url: str) -> None:
        super().__init__(page, base_url)
        self.path = "/my-page"

        # Locators
        self.my_button = "#my-button"
        self.my_input = "#my-input"

    def navigate(self) -> None:
        super().navigate(self.path)
        self.wait_for_page_load()

    def do_something(self, value: str) -> None:
        self.fill(self.my_input, value)
        self.click(self.my_button)
```

## Troubleshooting

### Connection Issues

- Verify `HTTP_URL` in `.env` points to the correct Keycase API endpoint
- Ensure your `AGENT_TOKEN` is valid and starts with `agt_`
- Check that your `AGENT_NAME` is unique within your organization
- If authentication fails, verify the token hasn't been revoked on the Keycase platform
- Ensure network allows WebSocket connections

### Browser Not Launching

```bash
playwright install
```

### Package Installation Errors

If `pip install` tries to compile a package from source (for example `Failed building wheel for greenlet`), your pip is probably too old to find the prebuilt packages. Upgrade it and retry:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If you are on a Python release that came out in the last few weeks, a compiled dependency (such as `greenlet`, used by Playwright) may not have published packages for it yet. Use the previous Python version until it does.

### Keyword Not Found

- Check the keyword is decorated with `@keyword("KeywordName")`
- Verify the file is in the `keywords/` directory
- Check console for syntax errors during hot reload

## Dependencies

- [`keycase-agent-sdk`](https://pypi.org/project/keycase-agent-sdk/) - Keycase platform communication (token-based auth, WebSocket)
- `playwright` - Browser automation
- `python-dotenv` - Environment configuration
- `watchdog` - File system monitoring for hot reload
- `pytest` / `pytest-html` - Keyword tests and HTML reports

## Links

- [Keycase Agent SDK on PyPI](https://pypi.org/project/keycase-agent-sdk/)
