import logging
from pathlib import Path

project_root = Path(__file__).resolve().parent.parent.parent
log_dir = project_root / "logs"
log_file = log_dir / "app.log"

DEFAULT_LOG_FORMAT = "%(asctime)s %(levelname)s %(name)s - %(message)s"
_is_logging_configured = False


def setup_logging(
    level: int = logging.INFO,
    log_format: str = DEFAULT_LOG_FORMAT,
) -> None:
    global _is_logging_configured

    if (
        _is_logging_configured
    ):  # If logger is configured, return the logger, not an error
        return

    log_dir.mkdir(parents=True, exist_ok=True)  # set up location to write logs to

    root_logger = logging.getLogger()  # start logger setup
    # Uvicorn has its own logger and handler, so we make our own and override the uvicorn
    root_logger.setLevel(level)

    formatter = logging.Formatter(log_format)

    file_handler_exists = False
    for handler in root_logger.handlers:
        is_target_file_handler = (
            isinstance(handler, logging.FileHandler)  # Does the handler exist
            and Path(getattr(handler, "baseFilename", "")).resolve()
            == log_file.resolve()  # AND is it our one
        )
        if is_target_file_handler:
            file_handler_exists = True
            break
    if not file_handler_exists:  # If it does not exist, create it
        file_handler = logging.FileHandler(log_file, mode="a")
        file_handler.setFormatter(formatter)
        root_logger.addHandler(file_handler)

    _is_logging_configured = True


def get_logger(name: str | None = None) -> logging.Logger:
    setup_logging()
    if name is None:
        return logging.getLogger()
    return logging.getLogger(
        name
    )  # put the name of the module inside to make it easier to read
