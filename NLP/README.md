# Komatsu NLP (Natural Language Processing) API

## Prerequisites

- Python 3.14 (3.14.6)

## Project Structure

```
KomatsuNLP/
+-- App/
¦   +-- Helper/
¦   ¦   +-- __init__.py          # Exports Config, Utility, csrf, parse_search
¦   ¦   +-- config.py            # Central config loaded from environment variables
¦   ¦   +-- csrf_protect.py      # Flask-WTF CSRF setup
¦   ¦   +-- parseinputsearch.py  # NLP search / fuzzy matching logic
¦   ¦   +-- utility.py           # Shared helper utilities
¦   +-- Routes/
¦   ¦   +-- __init__.py          # register_api_routes() and register_web_routes()
¦   ¦   +-- appinfo.py           # /api/app-info diagnostic endpoint (flask-smorest)
¦   ¦   +-- index.py             # / and /favicon.ico endpoints (plain Flask)
¦   ¦   +-- search.py            # /api/search NLP endpoint (flask-smorest)
¦   +-- Schemas/
¦   ¦   +-- __init__.py          # Re-exports all schemas
¦   ¦   +-- common.py            # ErrorResponseSchema (shared across endpoints)
¦   ¦   +-- search.py            # SearchQuerySchema, SearchBodySchema, SearchSuccessResponseSchema
¦   ¦   +-- appinfo.py           # AppInfoResponseSchema
¦   +-- Services/
¦   ¦   +-- Logger/
¦   ¦   ¦   +-- app_insights.py  # Application Insights initialisation
¦   ¦   ¦   +-- blob_handler.py  # Azure Blob Storage log handler
¦   ¦   ¦   +-- file_handler.py  # Daily rotating file log handler
¦   ¦   ¦   +-- logger.py        # get_logger factory and handler wiring
¦   ¦   ¦   +-- stream_handler.py# Console (stdout) log handler
¦   ¦   +-- __init__.py
¦   +-- Exceptions/              # Custom exception classes
¦   +-- Static/
¦   ¦   +-- css/
¦   ¦       +-- style.css
¦   +-- Templates/
¦   ¦   +-- index.html
¦   +-- __init__.py              # create_app() factory
+-- Startup/
¦   +-- shutdown.py              # Windows dev-server Ctrl+C shutdown suppression
¦   +-- startup-dev.sh           # Gunicorn startup script for Development
¦   +-- startup-uat.sh           # Gunicorn startup script for UAT
¦   +-- startup-prod.sh          # Gunicorn startup script for Production
+-- .env                         # Local dev environment variables (not committed)
+-- .flaskenv                    # Flask CLI settings (FLASK_APP, FLASK_DEBUG)
+-- app.py                       # Entry point - creates and exposes `app`
+-- requirements.txt             # Python dependencies
+-- README.md
```

## Setup

### pip — Old vs New Python

Python 3.x ships with `pip` built-in. The way you invoke it changed between older and newer Python versions.

#### Older Python (pip directly)

| Task | Command |
|---|---|
| Version check | `pip --version` |
| Install packages | `pip install -r requirements.txt` |
| List installed packages | `pip list` |

#### Newer Python 3.x (invoke via `python -m pip` or `pip3`)

| Task | Command |
|---|---|
| Only install pip (first time) | `python -m ensurepip --upgrade` |
| Only upgrade pip | `python -m pip install --upgrade pip` *or* `pip3 install --upgrade pip` |
| Version check | `python -m pip --version` *or* `pip3 --version` |
| Uninstall pip itself | `C:\Users\<user>\AppData\Local\Programs\Python\Python314\python.exe -m pip uninstall pip` |
| Install packages | `python -m pip install -r requirements.txt` *or* `pip3 install -r requirements.txt` |
| Install without cache (direct from internet) | `pip3 install --no-cache-dir -r requirements.txt` |
| List installed packages | `python -m pip list` *or* `pip3 list` |

> 💡 Always prefer `python -m pip` over `pip` directly on newer Python to ensure you are using the pip that belongs to the correct Python interpreter.

### Install Dependencies

```sh
python -m pip install -r requirements.txt
```

### Uninstall All Packages (clean slate)

To completely wipe all installed packages and start fresh:

```sh
pip3 freeze > packages.txt
pip3 uninstall -y -r packages.txt
del packages.txt
```

> ⚠️ This removes **every** package from the active Python environment. Only run this inside a virtual environment to avoid affecting your system Python.

## Environment Variables

### Required vs Optional (by environment)

| Variable | Local Dev | Azure App Service | Notes |
|----------|-----------|-------------------|-------|
| `CSRF_SECRET_KEY` | ⚪ Optional | 🔴 Mandatory | Locally, CSRF is skipped if not set |
| `APPLICATIONINSIGHTS_CONNECTION_STRING` | ⚪ Optional | 🔴 Mandatory (if `APPINSIGHTS_ENABLED=1`) | Locally, set `APPINSIGHTS_ENABLED=0` to skip |
| `AZURE_STORAGE_CONNECTION_STRING` | 🔴 Mandatory | 🔴 Mandatory (if `BLOBHANDLER_ENABLED=1`) | Only needed when blob logging is on |
| `BLOB_LOG_CONTAINER_NAME` | 🔴 Mandatory | 🔴 Mandatory (if `BLOBHANDLER_ENABLED=1`) | Only needed when blob logging is on |

> 💡 For local development, you can run the app with **zero secrets** by setting `APPINSIGHTS_ENABLED=0` and `BLOBHANDLER_ENABLED=0` in your `.env` file and leaving `CSRF_SECRET_KEY` empty.

### Generate `CSRF_SECRET_KEY`

The `CSRF_SECRET_KEY` is used to sign CSRF tokens. Generate a secure random value with:

```sh
python -c "import secrets; print(secrets.token_hex(32))"
```

Copy the output and add it to your `.env` file:

```
CSRF_SECRET_KEY=<paste-generated-value-here>
```

> ⚠️ Never commit your `.env` file or share the secret key. Generate a **unique key per environment** (local, staging, production).

## Validate (Check for Syntax Errors)

```sh
python -m compileall . -q
```

If no output → no errors ✅

## Run the Application

```sh
cd KomatsuNLP
python app.py
# or
flask run
```

The server will start at http://127.0.0.1:5000/ (Flask default).

### How the App Starts in Different Environments

| Environment | Command/Trigger | Who starts the server? | Needs `app.run()`? | Loads `.env`? |
|-------------|----------------|----------------------|---------------------|----------------|
| Local | `python app.py` | `app.run()` in your code | ✅ Yes | ⚠️ Only if `load_dotenv()` is called |
| Local | `flask run` | Flask CLI | ❌ No | ✅ Yes - Flask auto-loads `.env` (no `load_dotenv()` needed) |
| Azure (Windows) | IIS + wfastcgi imports `app` | wfastcgi (production server) | ❌ No | ❌ No - uses App Settings, not `.env` |
| Azure (Linux) | Gunicorn imports `app` | Gunicorn (production server) | ❌ No | ❌ No - uses App Settings, not `.env` |

- `python app.py` → Python executes the file, hits `app.run()` → server starts
- `flask run` → Flask finds `app.py`, grabs the `app` object, starts its own server
- Azure (Linux) → **Gunicorn** imports `app` object directly (e.g., `gunicorn app:app`)

**Key difference:**
- `flask run` → Flask starts its **own** development server (ignores `app.run()`)
- `python app.py` → Your code starts the server via `app.run()`
- Azure → Production server (wfastcgi/Gunicorn) starts the server - Flask's debug mode does NOT work here

**`.env` loading:**
- `python app.py` → `.env` is **only** loaded if you explicitly call `load_dotenv()` in your code
- `flask run` → Flask CLI **automatically** loads `.env` into the environment; calling `load_dotenv()` is not required
- Azure → Environment variables come from **App Settings**, so no `.env` file is used

### `__name__` Value in Different Environments

| Command | `__name__` value | `if __name__ == '__main__':` |
|---------|-----------------|------------------------------|
| `python app.py` | `'__main__'` | ✅ TRUE → `app.run()` executes |
| `flask run` | `'app'` | ❌ FALSE → skipped |
| wfastcgi (Azure Windows) | `'app'` | ❌ FALSE → skipped |
| Gunicorn (Azure Linux) | `'app'` | ❌ FALSE → skipped |

`if __name__ == '__main__': app.run()` is only needed for `python app.py`. Flask CLI and Azure skip it.

### Host Options

| Host | Meaning | Who can access |
|------|---------|----------------|
| `localhost` / `127.0.0.1` | Listen on localhost only | Only your own machine |
| `0.0.0.0` | Listen on all network interfaces | Any device on your network |

To run locally with a custom port:

```python
app.run(host='localhost', port=4449, debug=True)
```

URL: `http://localhost:4449/`

To make the app accessible on your network:

```python
app.run(host='0.0.0.0', port=8080, debug=True)
```

This makes the app available at:
- `http://127.0.0.1:8080` (from your machine)
- `http://<your-network-ip>:8080` (from other devices on the same network)

### Debug Mode

| Feature | `debug=True` | `debug=False` |
|---------|-------------|---------------|
| Auto-restart on code change | ✅ Yes | ❌ No |
| Detailed error page in browser | ✅ Yes | ❌ No (just "Internal Server Error") |
| Safe for production | ❌ No (exposes code) | ✅ Yes |

What controls debug mode:

| Command | Controlled by | File |
|---------|---------------|------|
| `flask run` | `FLASK_ENV` or `FLASK_DEBUG` | `.flaskenv` |
| `python app.py` | `app.run(debug=True/False)` | `app.py` |

`.flaskenv` values:

| Setting | Debug mode |
|---------|------------|
| `FLASK_ENV=development` | ✅ ON |
| `FLASK_ENV=production` | ❌ OFF |
| `FLASK_DEBUG=1` | ✅ ON |
| `FLASK_DEBUG=0` | ❌ OFF |

**Priority:** `FLASK_DEBUG` overrides `FLASK_ENV`

| `FLASK_ENV` | `FLASK_DEBUG` | Final debug mode |
|-------------|---------------|------------------|
| `development` | not set | ✅ ON |
| `development` | `1` | ✅ ON |
| `development` | `0` | ❌ OFF (override) |
| `production` | not set | ❌ OFF |
| `production` | `1` | ✅ ON (override) |

### Auto-Restart (`use_reloader`)

**Restart is controlled by:**

| Command | Controlled by |
|---------|---------------|
| `python app.py` | `use_reloader` in `app.run()` |
| `flask run` | `FLASK_DEBUG` (debug mode) |

The **reloader** watches your `.py` files and **auto-restarts** the server when you save a change - no manual restart needed.

| `use_reloader` | Behavior | Use when |
|----------------|----------|----------|
| `True` | Server **auto-restarts** on code change | Normal development |
| `False` | Server does **NOT** restart (manual restart) | Debugger breakpoints, heavy ML model load, or avoid running startup code twice |

```python
# Keep error pages, but turn OFF auto-restart
app.run(debug=True, use_reloader=False)
```

> 💡 With the reloader ON, Flask runs your script in **2 processes** (watcher + server), so startup code (prints, model load, `load_dotenv()`) runs **twice**. Set `use_reloader=False` to run it once.

### How Restart Works with `flask run`

`flask run` ignores `app.run()` - auto-restart is controlled by **debug mode** instead:

| Debug mode | Auto-restart? | Action needed |
|------------|---------------|---------------|
| `FLASK_DEBUG=1` (ON) | ✅ Yes | Just save - server restarts itself |
| `FLASK_DEBUG=0` (OFF) | ❌ No | Restart manually |

**When `FLASK_DEBUG=1` (current setup):** edit a `.py` file → save → server **auto-restarts**. ✅
*(Changes to `.env` / `.flaskenv` are NOT auto-reloaded - restart manually.)*

Override per run without editing `.flaskenv`:

```sh
flask run --reload      # force auto-restart ON
flask run --no-reload   # force auto-restart OFF
```

## API Endpoints

| Endpoint | Method | Description | In OpenAPI Spec |
|----------|--------|-------------|-----------------|
| `/` | GET | Welcome page — shows environment name | ❌ No |
| `/favicon.ico` | GET | Returns 204 No Content — suppresses browser retries | ❌ No |
| `/api/search` | GET | NLP search via query string `?input=` | ✅ Yes |
| `/api/search` | POST | NLP search via JSON body `{"input": "..."}` | ✅ Yes |
| `/api/app-info` | GET | Diagnostic info — Python version, paths, env vars | ✅ Yes |

## OpenAPI 3.0 & Azure APIM

This project uses **flask-smorest** to auto-generate an OpenAPI 3.0.3 specification from code decorators. No manual spec maintenance is required.

### Documentation UIs

| URL | UI | Purpose |
|-----|-----|---------|
| `/api/openapi/v3/docs` | Swagger UI | Interactive testing — send requests directly from the browser |
| `/api/openapi/v3/redoc` | ReDoc | Clean read-only documentation — ideal for sharing with teams |
| `/api/openapi/v3/openapi.json` | Raw spec | Machine-readable spec for APIM import |

### Adding a New API Endpoint

1. Create a `flask-smorest` Blueprint with a `MethodView` class in `App/Routes/`
2. Define request/response marshmallow schemas in `App/Schemas/`
3. Register the blueprint in `App/Routes/__init__.py` → `api_blueprints` list
4. The endpoint **automatically** appears in Swagger UI, ReDoc, and the OpenAPI spec

### Azure APIM Import

Import the spec into Azure API Management:

```bash
az apim api import \
  --resource-group <rg-name> \
  --service-name <apim-name> \
  --api-id komatsu-nlp-api \
  --path "komatsu" \
  --specification-format OpenApiJson \
  --specification-url "https://<your-app>.azurewebsites.net/api/openapi/v3/openapi.json"
```

### OpenAPI Configuration (Environment Variables)

| Variable | Default | Description |
|----------|---------|-------------|
| `API_TITLE` | `KomatsuNLP API` | API title shown in Swagger UI |
| `API_VERSION` | `v1` | API version |
| `OPENAPI_VERSION` | `3.0.3` | OpenAPI spec version |
| `OPENAPI_URL_PREFIX` | `/api/openapi/v3` | Base path for spec/docs endpoints |
| `API_BASE_URL_PREFIX` | `/api` | Base URL for all API routes (like BaseController) |

## Example Request

```sh
# GET request
curl "http://127.0.0.1:5000/api/search?input=Parts+Book"

# POST request
curl -X POST http://127.0.0.1:5000/api/search -H "Content-Type: application/json" -d "{\"input\": \"Parts Book\"}"
```

## Why `app.py` is the Startup File

- Flask auto-detects files named `app.py` or `wsgi.py` by convention
- Contains `app = Flask(__name__)` - creates the application instance
- Contains `if __name__ == '__main__': app.run()` - allows `python app.py` to work locally

If you rename it, you must set:

```sh
set FLASK_APP=your_filename.py
flask run
```

## Application Insights - One-Time Initialization & Thread Safety

Application Insights is enabled by `configure_app_insights()` in `App/Services/Logger/app_insights.py`. It must run **exactly once per process**, but Flask is **multithreaded** (the dev server and production WSGI servers such as Gunicorn handle requests on multiple threads). Because `configure_app_insights()` is triggered on the first request via `@app.before_request`, multiple threads can call it at the same time.

To make this safe, a **lock** guards the one-time setup:

```python
_configured = False
# Use a lock for one-time app initialization (e.g. enabling App Insights), because Flask is multithreaded.
_lock = threading.Lock()

def configure_app_insights() -> None:
    global _configured
    if _configured:          # Fast path: skip the lock once initialized
        return
    with _lock:              # Only the first callers enter here
        if _configured:      # Re-check inside the lock (double-checked locking)
            return
        # ... call configure_azure_monitor() exactly once ...
        _configured = True   # Set in `finally` so it never retries
```

**Why the lock is needed:**

| Concern | How the lock helps |
|---------|--------------------|
| Multiple threads hit `@app.before_request` at once | Only one thread runs setup; others wait, then skip via the inner check |
| `configure_azure_monitor()` must not run twice | The lock + `_configured` flag guarantee a single call per process |
| Performance on every request | The `if _configured` **fast path** returns without acquiring the lock once setup is done |
| Setup failure | `_configured = True` is set in `finally`, so it won't retry (or re-log the error) on every request |

**Notes:**

- A plain `threading.Lock` (not `RLock`) is enough - the locked code is not recursive and never calls `configure_monitoring()` again, so there is no deadlock risk.
- The lock only coordinates threads **within one process**. With multiple worker processes (e.g. Gunicorn workers), each process has its own lock and initializes its own exporter - which is the intended behavior.

## Logging Levels

Standard Python `logging` levels (higher number = more severe):

| Number | Level | Meaning |
|--------|-------|---------|
| 10 | `DEBUG` | Detailed information for debugging |
| 20 | `INFO` | General informational messages |
| 30 | `WARNING` | Something unexpected, but not an error |
| 40 | `ERROR` | A serious problem occurred |
| 50 | `CRITICAL` | Very severe error, program may stop |

### `logger.level` vs `logger.getEffectiveLevel()`

| Property | Source | Default |
|----------|--------|---------|
| `logger.level` | Set manually on the logger | `0` (`NOTSET`) |
| `logger.getEffectiveLevel()` | Inherited from the root logger if unset | `30` (`WARNING`) |

- By default the **effective level is `WARNING` (30)**, so the logger emits `WARNING`/`ERROR`/`CRITICAL` and **drops `DEBUG` and `INFO`** - those would never reach Application Insights.
- To send `INFO` (and above), set the level manually:

```python
logger.setLevel(20)  # or logging.INFO
```

After this, **both** `logger.level` **and** `logger.getEffectiveLevel()` return `20`.

> 💡 Set the level to `DEBUG` (10) to emit every level; to `INFO` (20) for INFO and above.

## Logging Architecture

### Two-Stage Filtering Flow

Python `logging` applies **two independent level gates** before a record is written anywhere. Understanding this is essential for tuning per-handler log levels correctly.

```
logger.info("msg")
      │
      ▼
[Stage 1] Logger level gate  ← logger.setLevel(X)
      │   Drops record if record.level < X, Default is WARNING if not set
      │   (record is GONE - no handler ever sees it)
      ▼
[Stage 2] Each handler's own filter ← handler.setLevel(Y)
      │   StreamHandler      – emits if record.level >= STREAMHANDLER_LOG_LEVEL
      │   FileHandler        – emits if record.level >= FILEHANDLER_LOG_LEVEL
      │   BlobStorageHandler – emits if record.level >= BLOBHANDLER_LOG_LEVEL
      ▼
[Propagate] record walks up to root logger → Azure Monitor handler
            (root logger's level is NOT re-checked during propagation,
             only the handler's own level matters here)
```

### Why `logger.setLevel(_effective_logger_level())` Is Needed

Handlers can only **raise** the bar set by the logger - they cannot lower it. If the logger is set to `WARNING` and a handler is set to `DEBUG`, `DEBUG` records are silently dropped at Stage 1 and never reach the handler.

`_effective_logger_level()` computes `min(stream_level, file_level, blob_level, appinsights_level)` - the **most verbose** (lowest number) level among all enabled handlers - and sets the logger to exactly that. This makes the logger a transparent gate, delegating all real filtering to the individual handlers.

**Example with independent per-handler levels:**

| Config | Level |
|---|---|
| `STREAMHANDLER_LOG_LEVEL` | `DEBUG` (10) |
| `FILEHANDLER_LOG_LEVEL` | `WARNING` (30) |
| `BLOBHANDLER_LOG_LEVEL` | `WARNING` (30) |
| `APPINSIGHTS_LOG_LEVEL` | `ERROR` (40) |

→ `_effective_logger_level()` returns `DEBUG` (the minimum = most verbose).
→ `logger.setLevel(DEBUG)` - the logger passes every record through.
→ StreamHandler emits: `DEBUG` and above.
→ FileHandler emits: `WARNING` and above.
→ BlobStorageHandler emits: `WARNING` and above.
→ AppInsights emits: `ERROR` and above.

If `logger.setLevel` were removed or hardcoded to `WARNING`, the StreamHandler set to `DEBUG` would silently receive nothing - Stage 1 would drop the records before any handler could see them.

### Why `monitoring.py` Sets the Level on the AppInsights Handler

`configure_azure_monitor()` attaches its handler to the **root logger**, not to the named `KomatsuNLP:*` loggers. There is no reference to that handler before the call, so `monitoring.py` uses a snapshot-diff pattern to find and configure it:

```python
root_logger = logging.getLogger()
existing_handlers = set(root_logger.handlers)   # snapshot before

configure_azure_monitor(connection_string=...)  # Azure adds its handler to root

for handler in root_logger.handlers:
    if handler not in existing_handlers:         # only the newly added handler(s)
        handler.setLevel(ai_level)               # apply APPINSIGHTS_LOG_LEVEL
```

This is correct because:
- When a record **propagates** from a named logger up to the root logger, Python's logging skips re-checking the root logger's own level - it goes **directly to the root's handlers**. So the level must be set on the handler itself.
- `_effective_logger_level()` in `logger.py` already includes `APPINSIGHTS_LOG_LEVEL` in its `min()` calculation, so the named logger will never drop a record prematurely that AppInsights is configured to receive.

### Summary

| What | Where | Role |
|---|---|---|
| `logger.setLevel(_effective_logger_level())` | `get_logger` in `logger.py` | Open gate - set to `min` of all handler levels so no record is silently dropped before reaching any handler |
| `console_handler.setLevel(STREAMHANDLER_LOG_LEVEL)` | `_build_handlers` in `logger.py` | Final filter for console output |
| `file_handler.setLevel(FILEHANDLER_LOG_LEVEL)` | `_build_handlers` in `logger.py` | Final filter for file output |
| `blob_handler.setLevel(BLOBHANDLER_LOG_LEVEL)` | `_build_handlers` in `logger.py` | Final filter for Azure Blob Storage output |
| `handler.setLevel(APPINSIGHTS_LOG_LEVEL)` | `monitoring.py` | Final filter for Application Insights, applied to the Azure Monitor handler on the root logger |

All five are needed and work together. The `logger.setLevel` line is the **coordinator** - without it, any handler configured more verbose than the others would silently receive nothing.

### Azure Blob Storage Handler

The `AzureBlobStorageHandler` in `logger.py` writes log records to Azure Blob Storage using **append blobs**, one dated blob per day.

| `.env` variable | Default | Description |
|---|---|---|
| `BLOBHANDLER_ENABLED` | `0` | Set to `1` to enable |
| `BLOBHANDLER_LOG_LEVEL` | `DEFAULT_LOG_LEVEL` | Log level for this handler |
| `BLOB_LOG_CONTAINER_NAME` | `app-logs` | Container that receives the log blobs |
| `AZURE_STORAGE_CONNECTION_STRING` | *(required by app)* | Reused - no extra credential needed |

Blob naming follows the same daily convention as `DailyFileHandler`:

```
app-logs/
  KomatsuNLP (2024-05-01).log
  KomatsuNLP (2024-05-02).log
  ...
```

The handler uses `AppendBlob` so each `emit()` is a single atomic network call. If the blob does not exist it is created automatically; if it already exists (e.g. after a process restart on the same day) records are appended to it.

## Troubleshooting

### `OSError: [WinError 10038]` when stopping with `Ctrl+C` (local dev)

When you stop the local development server with `Ctrl+C`, Werkzeug's background thread and OpenTelemetry's atexit callbacks can produce noisy tracebacks.

**This is handled automatically** by `Startup/shutdown.py`:
- `init_shutdown_suppression()` — installs a signal handler and threading excepthook to suppress the errors
- `force_exit()` — immediately terminates the process without running atexit callbacks

The suppression **only runs in local development** (when `WEBSITE_SITE_NAME` is not set). On Azure App Service, Gunicorn handles shutdown cleanly via SIGTERM.

**Why it happens (technical details):**

- The app runs with `debug=True, use_reloader=True`, so Werkzeug's reloader runs the actual web server in a **background thread** (`Thread-1 (serve_forever)`) while the main thread watches files for changes.
- On `Ctrl+C`, the main thread closes the listening **socket** while the server thread is still blocked inside `select.select()` on that same socket.
- On Windows, calling `select()` on an already-closed socket raises **`WinError 10038` ("not a socket")**. It is a harmless shutdown-time race condition inside Werkzeug's own internals (`werkzeug/serving.py` → `socketserver.py`), not in this project's code.
- It is more visible on **Python 3.14** (used here) because the bleeding-edge runtime is not yet fully hardened for Werkzeug's threaded-shutdown path; on Python 3.12 the same shutdown is usually silent.

**How to skip / avoid it:**

| Option | What to do | Result |
|--------|-----------|--------|
| Ignore it (recommended) | Nothing - the message is cosmetic | App already works correctly |
| Disable the reloader | Run with `app.run(debug=True, use_reloader=False)` | No background server thread, so no shutdown race |
| Use Python 3.12 locally | Create a 3.12 virtual environment for dev | Shutdown is silent |

> 💡 Do **not** add error-handling code in `app.py` for this - the exception is raised inside Werkzeug's threading internals, where the app has no clean hook to catch it.

## Azure Deployment (Linux)

### How Azure Linux Starts a Python App

On **Azure App Service Linux**, the Flask development server (`app.run()`) is **never used**. Azure uses **Gunicorn** as the production WSGI server. The startup command tells Azure how to launch the app via Gunicorn.

### Build settings — Azure Portal App Settings

These settings must be configured in **Azure Portal → App Service → Configuration → Application Settings**.

#### `SCM_DO_BUILD_DURING_DEPLOYMENT`

> *"Should a build happen when code is deployed?"*

| Value | Effect |
|---|---|
| `true` | After the zip is extracted, a build step runs — creates `.venv` and runs `pip install` |
| `false` | Zip is extracted and nothing else runs — no dependencies installed |

```
Deploy zip → Extract → Build? (SCM_DO_BUILD_DURING_DEPLOYMENT) → pip install, etc.
```

#### `ENABLE_ORYX_BUILD`

> *"Which build system should run the build?"*

| Value | Effect |
|---|---|
| `true` | Use **Oryx** — the modern Linux build engine (creates `.venv`, detects Python, runs `pip install`) |
| `false` | Use older Kudu build scripts — not recommended for Linux Python apps |

```
Build triggered → Which engine? (ENABLE_ORYX_BUILD) → Oryx handles it
```

#### `WEBSITES_CONTAINER_START_TIME_LIMIT`

> *"How long should Azure wait for the container to start before killing it?"*

| Value | Effect |
|---|---|
| Default (`230`) | Azure kills the container if it does not respond within **230 seconds** |
| `600` | Azure waits up to **600 seconds** before killing the container |

```
Container starts → Gunicorn loads → Workers load NLP model → App ready
                    ↑
     WEBSITES_CONTAINER_START_TIME_LIMIT = 600 seconds allowed for this whole process
```

**Why this matters for NLP apps:**

Each Gunicorn worker loads the NLP model into memory at startup. With multiple workers this happens in parallel — on memory-limited plans (B1/B2) this is slow. If the total time from container start to first HTTP response exceeds the limit, Azure kills the container and retries, which causes:

```
Container start failed      ← timeout exceeded
503 Service Unavailable     ← container never became ready
Repeated restarts           ← Azure keeps retrying and hitting the same timeout
```

| Scenario | Default 230 s | With 600 s |
|---|---|---|
| Cold start on B1 (1 core, 1.75 GB) | ❌ Often times out — model load is slow | ✅ Enough headroom |
| Cold start on B2 (2 cores, 3.5 GB) | ⚠️ Marginal — depends on model size | ✅ Safe |
| 4 workers loading model simultaneously | ❌ Very likely to timeout | ⚠️ May still be tight |
| 2 workers loading model sequentially | ⚠️ Depends on model size | ✅ Safe |

> ⚠️ This setting does **not** affect `gunicorn --timeout`. They control different timeouts:
>
> | Setting | Controls | Who enforces it |
> |---|---|---|
> | `WEBSITES_CONTAINER_START_TIME_LIMIT` | Time for the **container** to become ready (startup) | Azure App Service |
> | `gunicorn --timeout 600` | Time for a **worker** to respond to a **single request** | Gunicorn |

**Recommended value for this NLP app:** `600`

Set it in Azure Portal → App Service → **Configuration → Application Settings**:

```
WEBSITES_CONTAINER_START_TIME_LIMIT = 600
```

#### How they work together

| `SCM_DO_BUILD_DURING_DEPLOYMENT` | `ENABLE_ORYX_BUILD` | Result |
|---|---|---|
| `true` | `true` | ✅ Oryx runs `pip install` during deployment |
| `true` | `false` | Older Kudu scripts run — not recommended for Linux |
| `false` | `true` | ❌ No build at all — Oryx is enabled but never triggered |
| `false` | `false` | ❌ No build at all — dependencies never installed, app fails at runtime |

> ⚠️ Both must be set to `true` for Oryx to run. `SCM_DO_BUILD_DURING_DEPLOYMENT` decides **whether** to build; `ENABLE_ORYX_BUILD` decides **which engine** runs the build.

#### Full deployment flow

```
You push / deploy zip
      ↓
Azure extracts files to /home/site/wwwroot
      ↓
SCM_DO_BUILD_DURING_DEPLOYMENT=true  ← trigger the build step
      ↓
ENABLE_ORYX_BUILD=true               ← use Oryx as the build engine
      ↓
Oryx detects Python (finds requirements.txt / pyproject.toml / setup.py)
      ↓
Oryx creates .venv inside /home/site/wwwroot
      ↓
Oryx runs pip install using the detected dependency file
      ↓
Azure starts Gunicorn using that .venv's Python and your startup command
```

### Automatic virtual environment and dependency installation

When both build settings are `true`, the **Oryx build system** automatically:

1. Detects that the project is Python
2. Creates a fresh virtual environment (`.venv`) inside `/home/site/wwwroot`
3. Activates it
4. Installs dependencies by finding the first of these files in order:

| Priority | File | How Oryx installs |
|---|---|---|
| 1st | `requirements.txt` | `pip install -r requirements.txt` |
| 2nd | `pyproject.toml` | `pip install .` |
| 3rd | `setup.py` | `pip install .` |

**What this means for you:**

- You do **not** need to run `pip install` manually on the server
- You do **not** need to commit `.venv/` to the repo — Azure creates it fresh on every deployment
- `gunicorn` must be listed in your dependency file — Oryx installs it so Azure can use it to start the app
- If none of these three files exist, Oryx skips the install step and the app will fail at runtime with `ModuleNotFoundError`

#### Dependency file formats — samples and comparison

All three files achieve the same result for Azure deployment. The format differs.

---

**`requirements.txt` — used by this repo (simplest, most common)**

```
Flask==3.1.3
Flask-WTF==1.3.0
Werkzeug==3.1.8
python-dotenv==1.2.2
fuzzywuzzy==0.18.0
python-Levenshtein==0.27.3
azure-core==1.41.0
azure-storage-blob==12.30.0
azure-monitor-opentelemetry==1.8.8
gunicorn==26.0.0
```

- Plain text list of packages with pinned versions
- No project metadata, no build system config
- Read directly by `pip install -r requirements.txt`

---

**`pyproject.toml` — modern standard (PEP 517/518)**

```toml
[build-system]
requires = ["setuptools>=68"]
build-backend = "setuptools.backends.legacy:build"

[project]
name = "komatsu-nlp"
version = "1.0.0"
description = "Komatsu NLP (Natural Language Processing) API"
requires-python = ">=3.14"
dependencies = [
    "Flask==3.1.3",
    "Flask-WTF==1.3.0",
    "Werkzeug==3.1.8",
    "python-dotenv==1.2.2",
    "fuzzywuzzy==0.18.0",
    "python-Levenshtein==0.27.3",
    "azure-core==1.41.0",
    "azure-storage-blob==12.30.0",
    "azure-monitor-opentelemetry==1.8.8",
    "gunicorn==26.0.0",
]

[project.optional-dependencies]
dev = [
    "pytest",
    "black",
    "flake8",
]
```

- Full project metadata (name, version, Python version constraint)
- Supports optional dependency groups (e.g. `dev`, `test`)
- Oryx runs `pip install .` which reads `[project].dependencies`
- Recommended for new projects going forward

---

**`setup.py` — legacy (older projects)**

```python
from setuptools import setup, find_packages

setup(
    name="komatsu-nlp",
    version="1.0.0",
    description="Komatsu NLP (Natural Language Processing) API",
    python_requires=">=3.14",
    packages=find_packages(),
    install_requires=[
        "Flask==3.1.3",
        "Flask-WTF==1.3.0",
        "Werkzeug==3.1.8",
        "python-dotenv==1.2.2",
        "fuzzywuzzy==0.18.0",
        "python-Levenshtein==0.27.3",
        "azure-core==1.41.0",
        "azure-storage-blob==12.30.0",
        "azure-monitor-opentelemetry==1.8.8",
        "gunicorn==26.0.0",
    ],
    extras_require={
        "dev": [
            "pytest",
            "black",
            "flake8",
        ],
    },
)
```

- Python script executed by pip
- `install_requires` is the equivalent of `requirements.txt`'s package list
- `find_packages()` auto-discovers all Python packages in the project
- Considered legacy — `pyproject.toml` is the recommended replacement

---

**Comparison:**

| | `requirements.txt` | `pyproject.toml` | `setup.py` |
|---|---|---|---|
| Format | Plain text | TOML | Python script |
| Project metadata | ❌ No | ✅ Yes | ✅ Yes |
| Modern standard | ✅ Simple & universal | ✅ Yes (PEP 517/518) | ❌ Legacy |
| How pip reads it | `pip install -r` | `pip install .` | `pip install .` |
| Optional dep groups | ❌ No | ✅ Yes | ✅ Yes |
| Oryx priority | 🥇 1st | 🥈 2nd | 🥉 3rd |
| Best for | Simple apps | New projects | Maintaining old projects |

> 💡 **This repo uses `requirements.txt`** — it is the simplest and most universally supported format. For a Flask app that is not being distributed as a package, it is the correct choice.

### Startup scripts (`Startup/`)

Separate `startup.sh` scripts are provided for each environment, stored in the `Startup/` folder.

| File | Environment | Azure Portal Startup Command |
|---|---|---|
| `Startup/startup-dev.sh` | Development | `bash Startup/startup-dev.sh` |
| `Startup/startup-uat.sh` | UAT | `bash Startup/startup-uat.sh` |
| `Startup/startup-prod.sh` | Production | `bash Startup/startup-prod.sh` |

> ⚠️ **Gunicorn is a blocking process.** Anything placed **after** Gunicorn in the command (with `&&`, `;`, or as an argument) will **never execute**. Environment variables must always be set **before** Gunicorn.

1. Azure Portal ? App Service ? **Configuration** ? **General settings**
2. Find **Startup Command**
3. Enter the command for the target environment, e.g.:

| Separator | Behaviour |
|---|---|
| `&&` | Gunicorn starts **only if** `export` succeeded (exit code 0). Fails fast if setup fails. **Preferred.** |
| `;` | Gunicorn starts **always**, even if `export` failed. |

**The Portal Startup Command field and `startup.txt` are single-line only — newlines are not supported.** `startup.sh` is a real shell script and supports multiple lines; `&&` and `;` separators are not needed between commands — each line runs in sequence automatically.

#### How all 6 patterns translate to `startup.txt` and `startup.sh`

`startup.txt` behaves identically to the Azure Portal Startup Command — Azure reads its contents as a **single command string**, not as a shell script. The same single-line rules apply to both.

---

**Pattern 1 — Inline assignment ✅ (cleanest)**

*Azure Portal Startup Command / `startup.txt`:*
```
bash Startup/startup-prod.sh
```

*`startup.sh`:*
```sh
#!/bin/bash
MY_VAR="hello" gunicorn --bind=0.0.0.0 --timeout 600 --workers 4 app:app
```

> ?? **`bash Startup/startup-prod.sh` vs `./Startup/startup-prod.sh`**
> - `bash Startup/startup-prod.sh` — passes the file as an argument to bash. Execute permission (`chmod +x`) is **not required**. This is what Azure App Service uses.
> - `./Startup/startup-prod.sh` — the OS runs the file directly. **Requires `chmod +x`** or it fails with `Permission denied`.
>
> Always use `bash Startup/startup-prod.sh` in the Azure Portal Startup Command.

#### Script contents

**`Startup/startup-dev.sh`**

*Azure Portal Startup Command / `startup.txt`:*
```
export MY_VAR="hello" && gunicorn --bind=0.0.0.0 --timeout 600 --workers 4 app:app
```

*`startup.sh` — `&&` is not needed; use separate lines:*
```sh
#!/bin/bash
export MY_VAR="hello"
gunicorn --bind=0.0.0.0 --timeout 600 --workers 4 app:app
```

# Development environment startup script
# Azure Portal Startup Command: bash Startup/startup-dev.sh
#
# Workers formula: (2 x CPU cores) + 1
# Dev uses 2 workers — lower memory pressure, faster startup
# Reference: https://azure.microsoft.com/en-us/pricing/details/app-service/linux/

gunicorn --bind=0.0.0.0 --timeout 600 --workers 2 app:app
```
export MY_VAR="hello";gunicorn --bind=0.0.0.0 --timeout 600 --workers 4 app:app
```

**`Startup/startup-uat.sh`**

```sh
#!/bin/bash
export MY_VAR="hello"
gunicorn --bind=0.0.0.0 --timeout 600 --workers 4 app:app
```

# UAT environment startup script
# Azure Portal Startup Command: bash Startup/startup-uat.sh
#
# Workers formula: (2 x CPU cores) + 1
# UAT uses 2 workers — mirrors production memory profile for realistic testing
# Reference: https://azure.microsoft.com/en-us/pricing/details/app-service/linux/

gunicorn --bind=0.0.0.0 --timeout 600 --workers 2 app:app
```
❌ Gunicorn is a blocking process that never exits — `export` never runs.

**`Startup/startup-prod.sh`**

```sh
#!/bin/bash
gunicorn --bind=0.0.0.0 --timeout 600 --workers 4 app:app
export MY_VAR="hello"   # ❌ never reached — the line above never exits
```

# Production environment startup script
# Azure Portal Startup Command: bash Startup/startup-prod.sh
#
# Workers formula: (2 x CPU cores) + 1
# Prod uses 2 workers — NLP apps are memory heavy; each worker loads its own model copy
# Increase only if App Service plan has 2+ cores AND sufficient RAM
# Reference: https://azure.microsoft.com/en-us/pricing/details/app-service/linux/

gunicorn --bind=0.0.0.0 --timeout 600 --workers 4 app:app
```
gunicorn --bind=0.0.0.0 --timeout 600 --workers 4 app:app;export MY_VAR="hello"
```
❌ Gunicorn is a blocking process that never exits — `export` never runs.

#### Why separate scripts per environment

| Concern | Detail |
|---|---|
| Worker count | Dev uses `2` workers (lower memory pressure, faster startup). UAT mirrors Prod for realistic testing. |
| `APP_ENV` variable | Each script exports the correct value so the Flask app knows which environment it is running in. |
| Azure App Service per environment | Each environment (Dev / UAT / Prod) is a separate App Service instance. Set the matching startup command on each one. |
| Version controlled | Scripts are committed to the repo — startup configuration is tracked alongside code changes. |

#### `export VAR` and restarts — what actually happens

- On every restart, Azure starts a new shell and **re-runs the startup script from the beginning**.
- `export APP_ENV="production"` runs again on every restart — the variable is **not lost**.
- The real concerns with hard-coding values in startup scripts are:
  - The value is **baked into a deployed file** — changing it requires a redeployment.
  - It is **not visible or manageable** from the Azure Portal.
  - It is **not safe for secrets** — credentials in source-controlled files are a security risk.
- For secrets (`DB_PASSWORD`, `API_KEY`, etc.) always use **Azure Portal App Settings** or **Key Vault references**. Read them in the script by forwarding the already-injected env var:

*`startup.sh`:*
```sh
#!/bin/bash
gunicorn --bind=0.0.0.0 --timeout 600 --workers 4 app:app MY_VAR="hello"
# ❌ same error — invalid Gunicorn argument regardless of file type
```

---

#### Gunicorn worker count — how to choose

**Formula:**

*Azure Portal Startup Command / `startup.txt` — everything must be on one line:*
```
Workers = (2 × CPU cores) + 1
```

**Azure App Service plan reference** ([Azure Pricing](https://azure.microsoft.com/en-us/pricing/details/app-service/linux/)):

| Plan | Cores | RAM | Formula result | NLP recommendation |
|---|---|---|---|---|
| B1 / S1 | 1 | 1.75 GB | 3 | **2** — RAM too limited for 3 workers loading NLP models |
| B2 / S2 | 2 | 3.5 GB | 5 | **2** — each worker loads its own model copy; 3–4 workers risk OOM |
| B3 / S3 | 4 | 7 GB | 9 | **4** — sufficient cores and RAM |
| P1v2 / P1v3 | 1–2 | 3.5–8 GB | 3–5 | **2–3** — depends on RAM available |
| P2v2 / P2v3 | 2–4 | 7–16 GB | 5–9 | **4** — sufficient for production NLP workloads |

**When `startup.sh` is needed instead of `startup.txt`:**

Each Gunicorn worker is a separate process that loads its own copy of everything, including NLP models:

# Only needed when shell logic is required before Gunicorn starts
export DB_PASSWORD="$DB_PASSWORD"

gunicorn --bind=0.0.0.0 --timeout 600 --workers 4 app:app
```
4 workers × ~500 MB model = ~2 GB RAM used just for models
```
bash startup.sh
```

| Workers | Effect on NLP app |
|---|---|
| 1 | Safe but slow — one request at a time |
| **2** | **? Best balance** — handles concurrency, manageable memory, faster startup |
| 3–4 | Only if 2+ cores **and** enough RAM |
| 4+ | ? Risk of OOM crash and slow/failed startup if RAM is limited |

> ?? Too many workers on a memory-limited plan causes all workers to try loading the NLP model simultaneously at startup. This can exceed the container startup timeout (230 s) and cause `Container start failed` or `502 Bad Gateway` errors before the app ever serves a request.

**This repo uses `--workers 2` in all environments** as the safe default. Increase only after verifying the App Service plan has sufficient cores and RAM.

#### Gunicorn flag reference

| Flag | Value | Meaning |
|---|---|---|
| `--bind` | `0.0.0.0` | Listen on **all network interfaces**, port `8000` (Gunicorn default). This is the correct form for Azure App Service built-in Python runtime. |
| `--bind` | `0.0.0.0:$PORT` | Equivalent — `$PORT` is always `8000` on built-in Python runtime. Safe to use; reads the env var Azure sets. |
| `--bind` | `0.0.0.0:8000` | Equivalent — explicit hard-coded port. Same result as above on built-in Python runtime. |
| `--timeout` | `600` | Worker timeout in seconds. If a worker does not respond within 600 s, Gunicorn restarts it. Prevents 502 errors on slow cold starts or heavy NLP workloads. |
| `--workers` | `2` | Number of parallel worker processes. Formula: `(2 × CPU cores) + 1`. NLP apps use `2` — each worker loads its own model copy; more workers risk OOM on memory-limited plans. See worker count guide above. |
| `app:app` | *(positional)* | **`file:object`** — tells Gunicorn to import `app.py` and use the Flask object named `app` inside it. |

#### Port behaviour on Azure App Service built-in Python runtime

Azure App Service (built-in Python, not a custom container) has a fixed routing architecture:

```
Internet (HTTPS 443)
      ↓
Azure Reverse Proxy
      ↓
Port 8000  ← hardcoded — always 8000, cannot be changed
      ↓
Gunicorn → Flask app
```

**`$PORT` is always `8000`** on the built-in Python runtime. Azure injects it as an environment variable, but its value is fixed.

**All three of these are identical in behaviour:**

```
gunicorn --bind=0.0.0.0 --timeout 600 --workers 4 app:app          # 8000 implicit (Gunicorn default)
gunicorn --bind=0.0.0.0:$PORT --timeout 600 --workers 4 app:app    # 8000 via $PORT env var
gunicorn --bind=0.0.0.0:8000 --timeout 600 --workers 4 app:app     # 8000 explicit
```

> 💡 `gunicorn --bind=0.0.0.0 app:app` (no port) is the cleanest form. Gunicorn defaults to `8000`, which is exactly what Azure expects.

**What breaks and why:**

| Command | Result | Reason |
|---|---|---|
| `gunicorn --bind=0.0.0.0 app:app` | ✅ Works | Gunicorn listens on `8000` (default) — matches Azure proxy |
| `gunicorn --bind=0.0.0.0:$PORT app:app` | ✅ Works | `$PORT` resolves to `8000` — same result |
| `gunicorn --bind=0.0.0.0:8000 app:app` | ✅ Works | Explicit `8000` — matches Azure proxy |
| `gunicorn --bind=0.0.0.0:8001 app:app` | ❌ 502 Error | App listens on `8001`, Azure proxy forwards to `8000` — connection refused |
| `WEBSITES_PORT=3000` in App Settings | ❌ Ignored | `WEBSITES_PORT` only works for **custom Docker containers**, not the built-in Python runtime |

> ⚠️ **Port `8000` is the only valid port for Azure App Service built-in Python.** Any other port causes a `502 Bad Gateway` because the Azure reverse proxy always forwards to `8000` and cannot be reconfigured. Users always access the app on HTTPS port `443` — the internal port `8000` is never exposed publicly.

> ℹ️ **Want a custom port?** Switch to a **custom Docker container** deployment. `WEBSITES_PORT` is honoured in that model and can redirect the proxy to any port your container listens on.

#### What happens if no startup command is set

If there is no startup script set in the Azure Portal Startup Command field, Azure Oryx **auto-detects** the entry point and launches Gunicorn with its bare defaults:

```
gunicorn --bind=0.0.0.0 app:app     ← what Azure runs (no --timeout, no --workers)
```

**Default vs configured values:**

| Flag | Gunicorn Default | `Startup/startup-*.sh` value | Risk if using default |
|---|---|---|---|
| `--workers` | **1** | `4` | Only **1 request handled at a time** — all others queue up. App becomes very slow under any load. |
| `--timeout` | **30 seconds** | `600` | Any request taking longer than 30 s (NLP fuzzy search, cold start, App Insights init) causes a **502 Bad Gateway** — Gunicorn kills the worker. |
| `--bind` | `0.0.0.0:8000` | `0.0.0.0` | Same result — no risk here. |

**Symptoms when running with defaults:**

```
502 Bad Gateway            ← worker killed by the 30 s timeout (NLP ops are slow)
Requests queuing/hanging   ← only 1 worker handling everything
App Insights not initialised ← slow first-request monitoring setup hits the timeout
```

> ⚠️ Auto-detection **might** start the app, but the defaults are **not safe** for a production NLP app. The `Startup/startup-*.sh` scripts ensure the correct workers and timeout are always applied consistently without relying on Azure guessing correctly.

### Startup Command Priority

The Azure Portal Startup Command always takes precedence.

| Priority | Method | Where |
|---|---|---|
| 🥇 **1st (wins)** | Azure Portal | App Service → Configuration → General Settings → **Startup Command** |
| 🥈 **2nd (fallback)** | `Startup/startup-*.sh` | Set via Portal Startup Command pointing to the script |

> 💡 The Portal Startup Command should always be set to `bash Startup/startup-<env>.sh`. There is no automatic file detection for `.sh` scripts — the command must be explicitly configured.

### Summary of deployment files

| File | Format | Read by | Purpose |
|---|---|---|---|
| `Startup/startup-dev.sh` | Shell script | Azure App Service (runtime) | Gunicorn startup command for Development |
| `Startup/startup-uat.sh` | Shell script | Azure App Service (runtime) | Gunicorn startup command for UAT |
| `Startup/startup-prod.sh` | Shell script | Azure App Service (runtime) | Gunicorn startup command for Production |

## Azure Deployment (Windows) — IIS + wfastcgi

> ℹ️ This repo targets **Azure App Service Linux** (Gunicorn). This section is reference-only for the Windows hosting model. No `web.config` is present in this repo.

### What `web.config` does for Python on Windows App Service

On **Windows App Service**, IIS uses FastCGI + `wfastcgi.py` to host Python apps. `web.config` is not an application configuration file — it tells IIS how to start Python.

```xml
<?xml version="1.0" encoding="utf-8"?>
<configuration>
  <appSettings>
    <add key="WSGI_HANDLER" value="app.app"/>
    <add key="PYTHONPATH" value="D:\home\site\wwwroot"/>
    <add key="WSGI_LOG" value="D:\home\LogFiles\wfastcgi.log"/>
  </appSettings>
  <system.webServer>
    <handlers>
      <add name="PythonHandler" path="*" verb="*" modules="FastCgiModule"
           scriptProcessor="D:\home\python364x64\python.exe|D:\home\python364x64\wfastcgi.py"
           resourceType="Unspecified" requireAccess="Script"/>
    </handlers>
  </system.webServer>
</configuration>
```

| `<appSettings>` key | Purpose |
|---|---|
| `WSGI_HANDLER` | Module and object to load — `app.py` → `app` Flask instance (`app.app`) |
| `PYTHONPATH` | Adds `wwwroot` to Python's module search path |
| `WSGI_LOG` | wfastcgi startup and error log path |

### How `<appSettings>` reaches Python

wfastcgi reads `<appSettings>` at startup and **injects each key as an environment variable** before Python starts:

```python
import os

wsgi_handler = os.environ.get("WSGI_HANDLER")   # "app.app"
pythonpath   = os.environ.get("PYTHONPATH")      # "D:\home\site\wwwroot"
```

### `web.config` vs Azure Portal App Settings — priority

| Source | Priority | Notes |
|---|---|---|
| `web.config` `<appSettings>` | ✅ **Wins** | wfastcgi injects these first; same key in Azure Portal is overridden |
| Azure Portal App Settings | ❌ Overridden | Shadowed if the same key exists in `web.config` |

> ⚠️ If `WSGI_HANDLER` appears in both `web.config` and Azure Portal App Settings, the `web.config` value wins. Deploying a new `web.config` with a different value (e.g. `app.app1`) changes runtime behavior even if the Portal shows a different value — the Portal setting is ignored for that key.

**To verify which value is active at runtime:**

```python
import os
print(os.environ.get("WSGI_HANDLER"))   # shows the value wfastcgi actually injected
```

### Key Vault references and `web.config`

Key Vault references work in **Azure Portal App Settings only**. They do NOT work in `web.config`.

| Method | Key Vault reference supported? |
|---|---|
| Azure Portal App Settings | ✅ Yes — `@Microsoft.KeyVault(SecretUri=...)` resolved automatically |
| `web.config` `<appSettings>` | ❌ No — the literal reference string is passed as-is to Python |

✔ Correct approach (Azure Portal App Settings):

```
DB_PASSWORD = @Microsoft.KeyVault(SecretUri=https://myvault.vault.azure.net/secrets/DB-PASSWORD)
```

Flask reads it with no extra code:

```python
import os
db_password = os.getenv("DB_PASSWORD")   # Azure resolved the Key Vault reference before Python started
```

### Best practice for `web.config` on Windows App Service

| Keep in `web.config` (IIS bootstrap) | Move to Azure Portal App Settings |
|---|---|
| `WSGI_HANDLER` | `DB_PASSWORD`, `API_KEY`, `APP_ENV` |
| `PYTHONPATH` | Any Key Vault reference |
| `WSGI_LOG` | All application-level config |

```
web.config   = how to START Python (IIS/wfastcgi bootstrap only)
App Settings = how to CONFIGURE the Python app
```

### wfastcgi is Windows-only

wfastcgi depends on IIS and the FastCGI module, both of which are Windows-only. It is not used on Linux.

| Platform | Web server | Uses wfastcgi? | Startup config |
|---|---|---|---|
| Azure App Service Linux | Gunicorn | ❌ No | `startup.txt` or Azure Portal Startup Command |
| Azure App Service Windows | IIS + FastCGI | ✅ Yes | `web.config` |

Microsoft now recommends **Azure App Service Linux + Gunicorn** for new Python deployments.

## Configuration Sources on Azure

### Equivalent mapping: ASP.NET → Flask

| ASP.NET / .NET | Flask on Azure |
|---|---|
| `web.config` `<appSettings>` | Azure Portal App Settings |
| `Web.Release.config` transforms | Environment-specific App Settings per deployment slot |
| `ConfigurationManager.AppSettings["Key"]` | `os.getenv("KEY")` |
| `Configuration["Key"]` (.NET Core) | `os.getenv("KEY")` |
| `AddAzureKeyVault()` | Key Vault reference in App Settings (no SDK code needed) |

### How configuration reaches Flask on Azure Linux (Gunicorn)

```
Azure Key Vault
      ↓
App Service Key Vault Reference (App Settings)
      ↓
Environment Variable (injected by Azure before Gunicorn starts)
      ↓
os.getenv("MY_SECRET")
```

No `web.config`, no startup script exports, and no Key Vault SDK code required in the application.

### Gunicorn does NOT manage configuration

Gunicorn only starts the WSGI app. It has no mechanism to pass application settings:

```sh
gunicorn --set DB_PASSWORD=xxx   # ❌ this flag does not exist
```

Configuration must come from the environment:

| Source | Persistent? | Visible in Portal? | Recommended? |
|---|---|---|---|
| Azure Portal App Settings | ✅ Yes | ✅ Yes | ✅ Yes |
| Key Vault reference in App Settings | ✅ Yes | ✅ Yes | ⭐ Best |
| `.env` file | Local dev only | ❌ No | ✅ Local / ❌ Azure |
| `export VAR=val` in `startup.sh` | ❌ Lost on restart | ❌ No | ⚠️ Avoid |
| `web.config` `<appSettings>` | N/A | N/A | ❌ Linux only uses Gunicorn |

Flask reads the value the same way regardless of source:

```python
import os
db_password = os.getenv("DB_PASSWORD")
```

## References

| Topic | URL |
|---|---|
| Configure Python apps on Azure App Service — `requirements.txt` / `setup.py` not found | https://learn.microsoft.com/en-us/azure/app-service/configure-language-python#could-not-find-setuppy-or-requirementstxt |
| Azure App Service language-specific settings reference (Oryx / Python) | https://learn.microsoft.com/en-us/azure/app-service/reference-app-settings?tabs=oryx%2Cpython#language-specific-settings |
| Customize Gunicorn startup command on Azure App Service | https://learn.microsoft.com/en-us/azure/app-service/configure-language-python#customize-startup-command |
| Azure App Service Linux pricing (plan specs — cores, RAM) | https://azure.microsoft.com/en-us/pricing/details/app-service/linux/ |
