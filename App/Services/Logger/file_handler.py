import logging
import os
from datetime import datetime
from App.Helper.config import Config


class DailyFileHandler(logging.FileHandler):
    """Write log records to a dated local file under the log directory.

    File path::

        <LOG_DIR>/<LOG_FILE_PREFIX> (YYYY-MM-DD).log
        e.g.  python-flask-NLPLog/python-flask-NLP-log (2025-07-14).log

    Folder creation:
      - The log directory is created in ``__init__`` when the handler is
        first built, and again on every day rollover so the directory is
        always guaranteed to exist before the new file is opened.

    Daily file rotation:
      - A new dated file is opened automatically when the calendar day
        changes.  The previous file is closed first; the new one is
        opened lazily on the first write (``delay=True``).
    """

    def __init__(self, log_dir: str, level: int, formatter: logging.Formatter,
                 encoding: str = "utf-8"):
        self._log_dir = log_dir
        # Create the directory now so it exists before any record is written.
        try:
            os.makedirs(self._log_dir, exist_ok=True)
        except Exception as e:
            logging.getLogger(__name__).exception("Failed to create log directory '%s';Error : %s", self._log_dir, e)
        self._current_date = datetime.now().strftime("%Y-%m-%d")
        # delay=True: the file itself is only created on the first write,
        # not when the handler is constructed.
        super().__init__(self._build_path(self._current_date), encoding=encoding, delay=True)
        self.setLevel(level)
        self.setFormatter(formatter)

    def _build_path(self, date_str: str) -> str:
        return os.path.join(self._log_dir, f"{Config.LOG_FILE_PREFIX} ({date_str}).log")

    def emit(self, record: logging.LogRecord) -> None:
        try:
            today = datetime.now().strftime("%Y-%m-%d")
            if today != self._current_date:
                self._current_date = today
                # Re-create the directory in case it was removed while the app
                # was running, then point the handler at the new dated file.
                os.makedirs(self._log_dir, exist_ok=True)
                self.baseFilename = os.path.abspath(self._build_path(today))
                if self.stream:
                    self.stream.close()
                    self.stream = None  # Reopened lazily on the next write.
            super().emit(record)
        except Exception:
            self.handleError(record)
