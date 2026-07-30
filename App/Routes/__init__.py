# Routes package
from flask import Flask
from App.Routes.index import index_bp
from App.Routes.search import search_blp
from App.Routes.appinfo import appinfo_blp
from App.Helper.csrf_protect import csrf
from App.Exceptions import RouteRegistrationException

# API blueprints — registered via flask-smorest Api object
api_blueprints = [search_blp, appinfo_blp]

# Non-API blueprints (web UI) — registered directly with Flask
web_blueprints = [index_bp]


def register_api_routes(app: Flask) -> None:
    """Register API blueprints via flask-smorest (appear in OpenAPI spec)."""
    from flask_smorest import Api
    api = Api(app)
    base_prefix = app.config.get("API_BASE_URL_PREFIX", "/api")
    for blp in api_blueprints:
        try:
            csrf.exempt(blp)
            api.register_blueprint(blp, url_prefix=base_prefix)
        except Exception as e:
            raise RouteRegistrationException(blp.name, cause=e) from e


def register_web_routes(app: Flask) -> None:
    """Register web UI blueprints (not part of OpenAPI spec)."""
    for bp in web_blueprints:
        try:
            app.register_blueprint(bp)
        except Exception as e:
            raise RouteRegistrationException(bp.name, cause=e) from e