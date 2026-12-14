import logging

logger = logging.getLogger("compare")


def setup_logging(path: str = "compare.log") -> None:
    """Configure file logging once, from the entry point."""
    logging.basicConfig(
        format="%(asctime)s %(levelname)s %(message)s",
        filename=path,
        filemode="a",
        level=logging.INFO,
    )


def log(level: str, message: str, exc_info: bool = False) -> None:
    """Write a message to the log at the given level (info, warning, error)."""
    fn = getattr(logger, level.lower(), logger.info)
    fn(message, exc_info=exc_info)
