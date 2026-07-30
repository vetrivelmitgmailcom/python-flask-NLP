import logging
import threading
from App.Helper import Config
from App.Services.Logger.logger import get_logger, _resolve_level
from App.Exceptions import AppInsightsException

_configured = False
_lock = threading.Lock()
_log = get_logger(__name__)


def configure_app_insights() -> None:
    """Configure Azure Application Insights via the OpenTelemetry distro.

    Must be called **once per process**.  In practice it is triggered on
    the first HTTP request via ``@app.before_request`` so the Azure Monitor
    exporter is never initialised in the Werkzeug reloader's watcher
    process (which never serves requests).

    Thread safety
    -------------
    Flask is multithreaded; multiple concurrent requests may call this
    function at the same time before the first one finishes.  A
    double-checked lock around a ``_configured`` flag ensures
    ``configure_azure_monitor()`` is called exactly once:

    1. Fast path  - ``_configured`` is checked without the lock.  Once
       setup is done every subsequent call returns immediately.
    2. Locked path - only the first caller enters the lock and runs the
       setup; others wait, re-check ``_configured`` inside the lock, and
       exit without repeating the setup.
    3. ``finally`` - ``_configured`` is set inside a ``finally`` block so
       it is marked done even if an exception is raised, preventing
       repeated retries that would spam the logs.

    Application Insights log level
    -------------------------------
    ``configure_azure_monitor()`` attaches its handler to the **root
    logger**.  After the call the new handler(s) are identified via a
    snapshot-diff and ``APPINSIGHTS_LOG_LEVEL`` is applied to each one.
    """
    global _configured
    # Fast path: already attempted - skip the lock on every request.
    if _configured:
        return

    with _lock:
        if _configured:
            return

        if not Config.APPINSIGHTS_ENABLED:
            _configured = True
            _log.warning("APPINSIGHTS_ENABLED is off; Application Insights is disabled.")
            return

        connection_string = Config.APPLICATIONINSIGHTS_CONNECTION_STRING
        if not connection_string:
            _configured = True
            _log.warning("APPLICATIONINSIGHTS_CONNECTION_STRING not set; Application Insights is disabled.")
            return

        try:
            from azure.monitor.opentelemetry import configure_azure_monitor

            # Snapshot the root logger's existing handlers so we can
            # identify the new one(s) added by configure_azure_monitor().
            root_logger = logging.getLogger()
            existing_handlers = set(root_logger.handlers)

            configure_azure_monitor(connection_string=connection_string)

            # Apply APPINSIGHTS_LOG_LEVEL only to the newly attached handler(s).
            ai_level = _resolve_level(Config.APPINSIGHTS_LOG_LEVEL)
            for handler in root_logger.handlers:
                if handler not in existing_handlers:
                    handler.setLevel(ai_level)

            _log.info("Application Insights enabled via Azure Monitor OpenTelemetry.")
        except Exception as e:  # pragma: no cover - never break the app on telemetry errors
            raise AppInsightsException("Application Insights failed to initialise.", cause=e) from e
        finally:
            _configured = True  # Never retry, even if setup failed.