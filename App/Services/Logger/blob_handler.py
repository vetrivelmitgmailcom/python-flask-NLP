import logging
from datetime import datetime

class AzureBlobStorageHandler(logging.Handler):
    """Append log records to a daily Azure Blob Storage append blob.

    Blob path inside the container::

        <folder>/<LOG_FILE_PREFIX> (YYYY-MM-DD).log
        e.g.  python-flask-NLP/python-flask-NLP-log (2025-07-14).log

    Container and folder creation:
      - The container is created automatically if it does not exist.
      - The virtual folder is part of the blob name (Azure Blob Storage
        uses ``/`` as a virtual directory separator - no separate folder
        object is created).
      - A new dated blob is started automatically when the calendar day
        changes.  If the blob already exists (e.g. after a process
        restart on the same day) records are appended to it.

    Write strategy:
      - AppendBlob is used so every ``emit()`` call is a single, atomic
        ``append_block()`` network operation - no read-modify-write cycle.

    Thread safety:
      - The handler is shared across all loggers (built once in
        ``_build_handlers``).  Every ``emit()`` call enters the handler's
        internal lock inherited from ``logging.Handler.handle()``, so
        concurrent writes from multiple threads are serialised.

    Requires the ``azure-storage-blob`` package::

        pip install azure-storage-blob
    """

    def __init__(
        self,
        connection_string: str,
        container_name: str,
        folder: str,
        file_prefix: str,
        level: int,
        formatter: logging.Formatter,
    ):
        super().__init__()
        self._connection_string = connection_string
        self._container_name = container_name
        self._folder = folder.strip("/")  # normalise - no leading/trailing slash
        self._file_prefix = file_prefix
        self._current_date: str | None = None
        self._service_client = None   # BlobServiceClient - created on first emit
        self._blob_client = None      # BlobClient for the current dated blob
        self.setLevel(level)
        self.setFormatter(formatter)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _blob_name(self, date_str: str) -> str:
        """Return the full blob name including the virtual folder prefix."""
        return f"{self._folder}/{self._file_prefix} ({date_str}).log"

    def _ensure_container(self, container_client) -> None:
        """Create the container if it does not already exist."""
        from azure.core.exceptions import ResourceExistsError
        try:
            container_client.create_container()
        except ResourceExistsError:
            pass  # Container already exists - nothing to do.

    def _ensure_blob(self, container_client, date_str: str) -> None:
        """Create the daily append blob if it does not already exist.

        Sets ``self._blob_client`` and ``self._current_date`` so
        subsequent ``emit()`` calls reuse the same client until the day
        rolls over.
        """
        from azure.core.exceptions import ResourceExistsError
        blob = container_client.get_blob_client(self._blob_name(date_str))
        try:
            blob.create_append_blob()
        except ResourceExistsError:
            pass  # Blob already exists - just append to it.
        self._blob_client = blob
        self._current_date = date_str

    def _ensure_blob_client(self, date_str: str) -> None:
        """Ensure the container and the daily append blob both exist.

        Called on the very first ``emit()`` (``self._current_date`` is
        ``None``) and again whenever the calendar day changes so a fresh
        dated blob is started automatically.
        """
        from azure.storage.blob import BlobServiceClient

        # Build the service client once and reuse it across days.
        if self._service_client is None:
            self._service_client = BlobServiceClient.from_connection_string(
                self._connection_string
            )
        container_client = self._service_client.get_container_client(
            self._container_name
        )
        # Step 1 - create container if it does not exist.
        self._ensure_container(container_client)
        # Step 2 - create today's dated blob inside the virtual folder.
        self._ensure_blob(container_client, date_str)

    # ------------------------------------------------------------------
    # logging.Handler interface
    # ------------------------------------------------------------------

    def emit(self, record: logging.LogRecord) -> None:
        try:
            today = datetime.now().strftime("%Y-%m-%d")
            # Initialise on the first call (self._current_date is None) and
            # switch to a new blob automatically when the day rolls over.
            if today != self._current_date:
                self._ensure_blob_client(today)
            self._blob_client.append_block(
                (self.format(record) + "\n").encode("utf-8")
            )
        except Exception:
            self.handleError(record)
