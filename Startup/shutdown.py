"""
Windows dev-server shutdown noise suppression.

Werkzeug's background thread raises OSError 10038 on Ctrl+C (Windows only).
OpenTelemetry's LoggerProvider/MeterProvider atexit raises errors during thread join.

This module suppresses both issues for a clean local dev experience.
Does NOT affect production (Gunicorn handles SIGTERM cleanly).
"""
import os
import signal
import threading

_original_excepthook = threading.excepthook


def _suppress_shutdown_errors(args):
    """Silently ignore known shutdown noise from background threads."""
    if args.exc_type == OSError and "10038" in str(args.exc_value):
        return
    if args.exc_type == KeyboardInterrupt:
        return
    _original_excepthook(args)


def _sigint_handler(signum, frame):
    """Handle Ctrl+C by immediately terminating (skips noisy atexit callbacks)."""
    os._exit(0)


def init_shutdown_suppression() -> None:
    """Install signal handler and threading excepthook to suppress shutdown errors."""
    threading.excepthook = _suppress_shutdown_errors
    signal.signal(signal.SIGINT, _sigint_handler)


def force_exit() -> None:
    """Immediately terminate the process without running atexit callbacks."""
    os._exit(0)