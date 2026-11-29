import logging
from App.Helper.config import Config
from App.Services.Logger.stream_handler import build_stream_handler
from App.Services.Logger.file_handler import DailyFileHandler
from App.Services.Logger.blob_handler import AzureBlobStorageHandler
_LOGGER_PREFIX = "python-flask-NLP:"

# Handlers are built once and shared by every logger returned from get_logger.
_handlers = None

def _resolve_level(level):
    """Resolve a level given as ``None`` / name (e.g. ``"INFO"``) / number
    into a logging level integer.

    When ``level`` is ``None`` the central ``Config.DEFAULT_LOG_LEVEL`` is used.
    """
    if level is None:
        level = getattr(Config, "DEFAULT_LOG_LEVEL", "INFO")
    if isinstance(level, str):
        return int(level) if level.isdigit() else getattr(logging, level.upper(), logging.INFO)
    return level


def _effective_logger_level() -> int:
    """Return the level the logger itself should be set to.

    A logger only forwards a record to its handlers when the record's
    level is >= the logger's own level.  Each handler then applies its
    own independent level at Stage 2.  So the logger must be set to the
    *most verbose* (lowest number) level of all enabled handlers -
    including Application Insights whose handler lives on the root logger
    - otherwise records are silently dropped before any handler can see
    them.

    Why ``min()`` and not ``max()``:
      Level numbers are *inverse* to verbosity (DEBUG=10 is most verbose,
      CRITICAL=50 is least).  ``max()`` would pick the most *restrictive*
      handler and silently discard records a more verbose handler should
      emit.  ``min()`` picks the most *verbose* level, making the logger
      a transparent gate and delegating all real filtering to the handlers.
    """
    levels = []
    if Config.STREAMHANDLER_ENABLED:
        levels.append(_resolve_level(Config.STREAMHANDLER_LOG_LEVEL))
    if Config.FILEHANDLER_ENABLED:
        levels.append(_resolve_level(Config.FILEHANDLER_LOG_LEVEL))
    if Config.BLOBHANDLER_ENABLED:
        levels.append(_resolve_level(Config.BLOBHANDLER_LOG_LEVEL))
    if Config.APPINSIGHTS_ENABLED:
        levels.append(_resolve_level(Config.APPINSIGHTS_LOG_LEVEL))
    return min(levels) if levels else _resolve_level(Config.DEFAULT_LOG_LEVEL)


def _build_handlers() -> list:
    """Create all enabled handlers exactly once and cache them.

    Each handler lives in its own module under ``App/Services/Logger/``
    and receives its own level and the shared formatter so every
    destination can be tuned independently via .env.
    """
    global _handlers
    if _handlers is not None:
        return _handlers

    formatter = logging.Formatter("%(asctime)s %(name)s: %(levelname)-8s %(message)s")
    handlers = []

    if Config.STREAMHANDLER_ENABLED:
        try:
            handlers.append(
                build_stream_handler(
                    level=_resolve_level(Config.STREAMHANDLER_LOG_LEVEL),
                    formatter=formatter
                )
            )
        except Exception as e:
            logging.getLogger(__name__).exception("Failed to build stream handler; stream logging disabled; Error : %s", e)

    if Config.FILEHANDLER_ENABLED:
        try:
            handlers.append(
                DailyFileHandler(
                    log_dir=Config.LOG_DIR,
                    level=_resolve_level(Config.FILEHANDLER_LOG_LEVEL),
                    formatter=formatter
                )
            )
        except Exception as e:
            logging.getLogger(__name__).exception("Failed to build file handler; file logging disabled; Error : %s", e)

    if Config.BLOBHANDLER_ENABLED:
        try:
            import azure.storage.blob  # noqa: F401 - verify package is installed
        except ImportError as exc:
            raise ImportError(
                "BLOBHANDLER_ENABLED requires 'azure-storage-blob; Install it with: pip install azure-storage-blob"
            ) from exc
        try:
            handlers.append(
                AzureBlobStorageHandler(
                    connection_string=Config.AZURE_STORAGE_CONNECTION_STRING,
                    container_name=Config.BLOB_LOG_CONTAINER_NAME,
                    folder=Config.BLOB_LOG_FOLDER,
                    file_prefix=Config.LOG_FILE_PREFIX,
                    level=_resolve_level(Config.BLOBHANDLER_LOG_LEVEL),
                    formatter=formatter
                )
            )
        except Exception as e:
            logging.getLogger(__name__).exception("Failed to build Azure Blob Storage handler; blob logging disabled; Error : %s", e)

    _handlers = handlers
    return _handlers


def get_logger(name: str, level=None) -> logging.Logger:
    """Return a logger named ``python-flask-NLP:<name>``.

    Call as ``get_logger(__name__)`` from every module.  The three local
    handlers (stream, file, blob) are attached here; the Application
    Insights handler is attached to the root logger by
    ``configure_app_insights()`` in ``app_insights.py`` and reached via
    log propagation.

    Parameters
    ----------
    name:
        Typically ``__name__`` of the calling module.
    level:
        Override the effective level for this specific logger.  Leave as
        ``None`` (the default) to use the minimum of all enabled handler
        levels so no record is silently dropped at Stage 1.
    """
    logger = logging.getLogger(_LOGGER_PREFIX + name)
    try:
        logger.setLevel(_effective_logger_level() if level is None else _resolve_level(level))
    except Exception as e:
        logging.getLogger(__name__).exception("Failed to set level for logger '%s'; defaulting to WARNING; Error : %s", name, e)
        logger.setLevel(logging.WARNING)

    # Attach the shared handlers only once per named logger.
    if not logger.handlers:
        try:
            for handler in _build_handlers():
                logger.addHandler(handler)
        except Exception as e:
            logging.getLogger(__name__).exception("Failed to attach handlers to logger '%s'; Error : %s", name, e)

    # propagate=False prevents records from bubbling up to the root logger.
    # configure_azure_monitor() attaches its own StreamHandler to the root
    # logger; leaving propagate=True would cause every log line to be printed
    # twice once Application Insights is configured.
    logger.propagate = False

    return logger
