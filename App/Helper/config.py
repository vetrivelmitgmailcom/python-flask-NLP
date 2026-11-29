import os
import logging
from dotenv import load_dotenv
from App.Helper import Utility
from App.Exceptions import MissingEnvironmentVariableException


def _is_azure() -> bool:
    """Return True if running on Azure App Service."""
    return bool(os.getenv("WEBSITE_SITE_NAME") or os.getenv("WEBSITE_HOSTNAME"))


def _is_local() -> bool:
    """Return True if running in local development (not Azure)."""
    return not _is_azure()


# Load .env only for local development; Azure App Service uses App Settings
if _is_local():
    try:
        load_dotenv()
    except Exception as e:
        logging.getLogger(__name__).exception("Failed to load .env file; Error : %s", e)


class Config:
    """Central application configuration loaded from environment variables."""

    # --- App ---
    APP_ENV = (os.getenv("APP_ENV") or "").lower()

    # --- Flask ---
    CSRF_SECRET_KEY = os.getenv("CSRF_SECRET_KEY")

    # --- Azure Storage ---
    AZURE_STORAGE_CONNECTION_STRING = os.getenv("AZURE_STORAGE_CONNECTION_STRING")
    AZURE_STORAGE_FOLDER_PATH       = os.getenv("AZURE_STORAGE_FOLDER_PATH")
    BLOB_LOG_CONTAINER_NAME = os.getenv("BLOB_LOG_CONTAINER_NAME")
    BLOB_LOG_FOLDER         = os.getenv("BLOB_LOG_FOLDER",    "python-flask-NLP")

    # --- Application Insights ---
    APPLICATIONINSIGHTS_CONNECTION_STRING = os.getenv("APPLICATIONINSIGHTS_CONNECTION_STRING")

    # --- OpenAPI / flask-smorest ---
    API_TITLE = os.getenv("API_TITLE", "python-flask-NLP API")
    API_VERSION = os.getenv("API_VERSION", "v1")
    OPENAPI_VERSION = os.getenv("OPENAPI_VERSION", "3.0.3")
    OPENAPI_URL_PREFIX = os.getenv("OPENAPI_URL_PREFIX", "/api/openapi/v3")
    OPENAPI_JSON_PATH = os.getenv("OPENAPI_JSON_PATH", "openapi.json")
    OPENAPI_SWAGGER_UI_PATH = os.getenv("OPENAPI_SWAGGER_UI_PATH", "/docs")
    OPENAPI_SWAGGER_UI_URL = os.getenv("OPENAPI_SWAGGER_UI_URL", "https://cdn.jsdelivr.net/npm/swagger-ui-dist/")
    OPENAPI_REDOC_PATH = os.getenv("OPENAPI_REDOC_PATH", "/redoc")
    OPENAPI_REDOC_URL = os.getenv("OPENAPI_REDOC_URL", "https://cdn.jsdelivr.net/npm/redoc@latest/bundles/redoc.standalone.js")

    # Base URL prefix for all API endpoints
    API_BASE_URL_PREFIX = os.getenv("API_BASE_URL_PREFIX", "/api")

    # --- Logging: handler toggles ---
    STREAMHANDLER_ENABLED = Utility.NullToBool(os.getenv("STREAMHANDLER_ENABLED"))
    FILEHANDLER_ENABLED   = Utility.NullToBool(os.getenv("FILEHANDLER_ENABLED"))
    BLOBHANDLER_ENABLED   = Utility.NullToBool(os.getenv("BLOBHANDLER_ENABLED"))
    APPINSIGHTS_ENABLED   = Utility.NullToBool(os.getenv("APPINSIGHTS_ENABLED"))

    # --- Logging: levels (DEBUG/INFO/WARNING/ERROR/CRITICAL or 10/20/30/40/50) ---
    DEFAULT_LOG_LEVEL        = os.getenv("DEFAULT_LOG_LEVEL", "WARNING")
    STREAMHANDLER_LOG_LEVEL  = os.getenv("STREAMHANDLER_LOG_LEVEL", DEFAULT_LOG_LEVEL)
    FILEHANDLER_LOG_LEVEL    = os.getenv("FILEHANDLER_LOG_LEVEL",   DEFAULT_LOG_LEVEL)
    BLOBHANDLER_LOG_LEVEL    = os.getenv("BLOBHANDLER_LOG_LEVEL",   DEFAULT_LOG_LEVEL)
    APPINSIGHTS_LOG_LEVEL    = os.getenv("APPINSIGHTS_LOG_LEVEL",   DEFAULT_LOG_LEVEL)

    # --- Logging: file and blob output paths ---
    LOG_DIR               = os.getenv("LOG_DIR",            "python-flask-NLPLog")
    LOG_FILE_PREFIX       = os.getenv("LOG_FILE_PREFIX",    "python-flask-NLP-log")

    @staticmethod
    def validate() -> None:
        """Fail fast if any required environment variable is missing.

        CSRF_SECRET_KEY and APPLICATIONINSIGHTS_CONNECTION_STRING are mandatory
        on Azure App Service but optional in local development.
        """
        required = {}

        if _is_azure():
            # CSRF is mandatory on Azure
            required["CSRF_SECRET_KEY"] = Config.CSRF_SECRET_KEY
        else:
            # Local development — use fallback key if not provided
            if not Config.CSRF_SECRET_KEY:
                Config.CSRF_SECRET_KEY = "local-dev-insecure-key"

        # App Insights connection string is mandatory only on Azure when enabled
        if Config.APPINSIGHTS_ENABLED and _is_azure():
            required["APPLICATIONINSIGHTS_CONNECTION_STRING"] = Config.APPLICATIONINSIGHTS_CONNECTION_STRING
        if Config.BLOBHANDLER_ENABLED:
            required["AZURE_STORAGE_CONNECTION_STRING"] = Config.AZURE_STORAGE_CONNECTION_STRING
            required["BLOB_LOG_CONTAINER_NAME"]         = Config.BLOB_LOG_CONTAINER_NAME

        missing = [name for name, value in required.items() if not value]
        if missing:
            raise MissingEnvironmentVariableException(missing)