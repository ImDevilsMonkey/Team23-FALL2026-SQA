import logging


def getForensicLogger():
    logger = logging.getLogger("slikube")
    if not logger.handlers:
        handler = logging.FileHandler("slikube_forensics.log")
        handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(module)s.%(funcName)s | %(message)s"))
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
        logger.propagate = False
    return logger
