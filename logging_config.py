import logging
from pathlib import Path
from logging.handlers import RotatingFileHandler

def configure_logging(log_file):
    logger = logging.getLogger()
    logger.setLevel(level=logging.DEBUG)
    file_handler = RotatingFileHandler(
        filename=log_file,
        maxBytes=1048576,
        backupCount=3,
        encoding="utf-8",
    )
    file_handler.setLevel(level=logging.DEBUG)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level=logging.INFO)
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)s | %(name)s | %(lineno)d | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)


if __name__ == "__main__":
    log_file = Path.cwd()/"shipment.log"
    configure_logging(log_file)