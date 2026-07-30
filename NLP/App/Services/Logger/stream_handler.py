import logging

def build_stream_handler(level: int, formatter: logging.Formatter) -> logging.StreamHandler:
    """Create and return a configured :class:`logging.StreamHandler`.

    Writes formatted log records to *stderr* (the default stream).
    The level and formatter are applied immediately so the caller
    only needs to attach it to a logger.
    """
    try:
        handler = logging.StreamHandler()
        handler.setLevel(level)
        handler.setFormatter(formatter)
        return handler
    except Exception as e:
        logging.getLogger(__name__).exception("Failed to build StreamHandler; Error : %s", e)
        raise