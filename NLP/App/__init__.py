# App package
import logging
from flask import Flask
from flask.json.provider import DefaultJSONProvider
from App.Helper import init_CSRFProtect, Config
from App.Services import configure_app_insights, get_logger
from App.Exceptions import ConfigurationException, CSRFInitException, RouteRegistrationException


class CompactJSONProvider(DefaultJSONProvider):
    """JSON provider that omits the trailing newline Flask 3.x appends."""

    def response(self, *args, **kwargs):
        resp = super().response(*args, **kwargs)
        resp.data = resp.data.rstrip(b"\n")
        return resp

try:
    logger = get_logger(__name__)
except Exception:
    logger = logging.getLogger(__name__)


def create_app(config_class: type = Config) -> Flask:
    app = Flask(__name__)
    app.json_provider_class = CompactJSONProvider
    app.json = CompactJSONProvider(app)

    # Load configuration in app.config() and fail fast if anything required is missing
    try:
        config_class.validate()
        app.config.from_object(config_class)
    except Exception as e:
        logger.exception("Failed to load or validate application configuration; Error : %s", e)
        raise ConfigurationException("Application configuration failed to load or validate.", cause=e) from e

    # Enable Application Insights lazily, on the first request only. This keeps
    # the Azure Monitor exporter out of the Werkzeug debug reloader's parent
    # "watcher" process (which never serves requests), whose background flush
    # hooks would otherwise block the reloader and make the app appear to hang.
    @app.before_request
    def _enable_monitoring():
        try:
            configure_app_insights()
        except Exception as e:
            logger.exception("Failed to configure Application Insights on first request; Error : %s", e)

    #CSRF Protect
    try:
        init_CSRFProtect(app)
    except Exception as e:
        logger.exception("Failed to initialise CSRF protection; Error : %s", e)
        raise CSRFInitException("CSRF protection failed to initialise.", cause=e) from e

    # Register API blueprints via flask-smorest (OpenAPI spec + Swagger UI + ReDoc)
    try:
        from App.Routes import register_api_routes
        register_api_routes(app)
    except Exception as e:
        logger.exception("Failed to register API blueprints; Error : %s", e)
        raise RouteRegistrationException("api blueprints", cause=e) from e

    # Register web UI blueprints (NOT in OpenAPI spec)
    try:
        from App.Routes import register_web_routes
        register_web_routes(app)
    except Exception as e:
        logger.exception("Failed to register web routes; Error : %s", e)
        raise RouteRegistrationException("web blueprints", cause=e) from e

    return app