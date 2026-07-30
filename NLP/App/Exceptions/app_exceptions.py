class KomatsuNLPBaseException(Exception):
    """Base exception for all KomatsuNLP application errors.

    Every custom exception in this project inherits from this class so
    callers can catch all application-level errors with a single
    ``except KomatsuNLPBaseException`` clause when needed.
    """

    def __init__(self, message: str, cause: Exception = None):
        super().__init__(message)
        self.cause = cause

    def __str__(self) -> str:
        if self.cause:
            return f"{super().__str__()} | Caused by: {type(self.cause).__name__}: {self.cause}"
        return super().__str__()


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

class ConfigurationException(KomatsuNLPBaseException):
    """Raised when application configuration fails to load or validate."""


class MissingEnvironmentVariableException(ConfigurationException):
    """Raised when one or more required environment variables are absent."""

    def __init__(self, missing_vars: list[str]):
        self.missing_vars = missing_vars
        super().__init__(
            f"Missing required environment variables: {', '.join(missing_vars)}"
        )


# ---------------------------------------------------------------------------
# Application startup
# ---------------------------------------------------------------------------

class AppStartupException(KomatsuNLPBaseException):
    """Raised when the Flask application fails to create or start."""


class CSRFInitException(KomatsuNLPBaseException):
    """Raised when CSRF protection cannot be initialised."""


class RouteRegistrationException(KomatsuNLPBaseException):
    """Raised when a Flask blueprint fails to register."""

    def __init__(self, blueprint_name: str, cause: Exception = None):
        self.blueprint_name = blueprint_name
        super().__init__(
            f"Failed to register blueprint '{blueprint_name}'", cause
        )


# ---------------------------------------------------------------------------
# Azure / telemetry
# ---------------------------------------------------------------------------

class AppInsightsException(KomatsuNLPBaseException):
    """Kept for external use; not raised internally as Application Insights is optional."""