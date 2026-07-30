import logging
from App import create_app
from App.Services import get_logger
from App.Exceptions import AppStartupException
from App.Helper import _is_local
from Startup.shutdown import init_shutdown_suppression, force_exit

# Only suppress shutdown noise in local development (not on Azure App Service).
if _is_local():
    init_shutdown_suppression()

try:
    logger = get_logger(__name__)
except Exception:
    logger = logging.getLogger(__name__)

try:
    app = create_app()
except Exception as e:
    logger.exception("Failed to create Flask application; Error : %s", e)
    raise AppStartupException("Flask application failed to create.", cause=e) from e

if __name__ == "__main__":
    try:
        app.run(debug=True, use_reloader=True)
    except KeyboardInterrupt:
        # Immediately terminate without running atexit callbacks (prevents
        # OpenTelemetry MeterProvider.shutdown from hanging on thread join).
        force_exit()
    except Exception as e:
        logger.exception("Flask application failed to start; Error : %s", e)
        raise AppStartupException("Flask application failed to start.", cause=e) from e