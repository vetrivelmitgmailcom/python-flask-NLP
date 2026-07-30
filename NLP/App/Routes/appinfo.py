import os
import sys
import platform
from flask.views import MethodView
from flask_smorest import Blueprint, abort
from App.Schemas.appinfo import AppInfoResponseSchema
from App.Schemas.common import ErrorResponseSchema
from App.Services import get_logger

appinfo_blp = Blueprint(
    "appinfo",
    __name__,
    description="Application runtime information and health check",
)
logger = get_logger(__name__)


@appinfo_blp.route("/app-info")
class AppInfoResource(MethodView):
    """Provides runtime environment details for diagnostics."""

    @appinfo_blp.response(200, AppInfoResponseSchema)
    @appinfo_blp.alt_response(500, schema=ErrorResponseSchema, description="Internal server error")
    def get(self):
        """Get application runtime information"""
        try:
            return {
                "python": {
                    "executable": sys.executable,
                    "version": sys.version,
                    "PYTHONPATH": os.environ.get("PYTHONPATH", "not set"),
                },
                "platform": {
                    "platform": platform.platform(),
                    "hostname": platform.node(),
                },
                "gunicorn": {
                    "pid": os.getpid(),
                    "PORT": os.environ.get("PORT", "not set"),
                },
                "app": {
                    "cwd": os.getcwd(),
                    "__file__": __file__,
                },
                "website": {
                    "WEBSITE_SITE_NAME": os.environ.get("WEBSITE_SITE_NAME", "not set"),
                    "WEBSITE_HOSTNAME": os.environ.get("WEBSITE_HOSTNAME", "not set"),
                },
            }
        except Exception as e:
            logger.exception("Failed to retrieve app info; Error : %s", e)
            abort(500, message="Something went wrong, please contact admin")