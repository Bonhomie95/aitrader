import logging
from config.settings import settings

def setup_logger(name: str):
    logging.basicConfig(
        level=settings.LOG_LEVEL,
        format="%(asctime)s | %(levelname)s | %(message)s",
    )
    return logging.getLogger(name)
