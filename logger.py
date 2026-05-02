import logging

class _FMT(logging.Formatter):
    reset = "\x1b[0m"
    FMT = "[%(asctime)s] [%(name)s :: %(levelname)s] - %(message)s (%(filename)s:%(lineno)d)"

    FORMATS = {
        logging.DEBUG: "\x1b[38;20m" + FMT + reset,
        logging.INFO: "\x1b[1;32m" + FMT + reset,
        logging.WARNING: "\x1b[33;20m" + FMT + reset,
        logging.ERROR: "\x1b[31;20m" + FMT + reset,
        logging.CRITICAL: "\x1b[31;1m" + FMT + reset
    }

    def format(self, record):
        log_fmt = self.FORMATS.get(record.levelno)
        formatter = logging.Formatter(log_fmt)
        return formatter.format(record)
    
class Logger(logging.Logger):
    def __init__(self, name, level=logging.INFO):
        super().__init__(name, level)

        hdl = logging.StreamHandler()
        hdl.setFormatter(_FMT())

        self.addHandler(hdl)