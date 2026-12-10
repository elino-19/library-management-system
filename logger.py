import logging
from pathlib import Path

LOG_FILE = Path(__file__).resolve().parent / "error_log.txt"


def setup_logger():
    """Configure the application error logger."""

    logging.basicConfig(
        filename=LOG_FILE,
        level=logging.ERROR,
        format="%(asctime)s - %(levelname)s - %(message)s",
        encoding="utf-8"
    )

    return logging.getLogger("library_management")


logger = setup_logger()