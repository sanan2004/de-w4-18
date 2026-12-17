import logging
from .config import LOG_FILE

def get_logger(name="pipeline"):
    log = logging.getLogger(name)
    if not log.handlers:
        LOG_FILE.parent.mkdir(exist_ok=True)
        fh = logging.FileHandler(LOG_FILE, encoding="utf-8")
        fh.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
        sh = logging.StreamHandler(); sh.setFormatter(fh.formatter)
        log.addHandler(fh); log.addHandler(sh); log.setLevel(logging.INFO)
    return log
