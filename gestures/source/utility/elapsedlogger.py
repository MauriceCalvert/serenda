import logging
import os
import time
from datetime import datetime, timedelta
from pathlib import Path
from colorlog import ColoredFormatter
# Sample usage:
# logger: ElapsedLogger = get_logger()
# logger.debug("doing something")

class _ElapsedTimeFormatter(logging.Formatter):

    def __init__(self, start_time: float, fmt: str | None = None, datefmt: str | None = None):
        super().__init__(fmt, datefmt)
        self.start_time = start_time

    def format(self, record: logging.LogRecord) -> str:
        elapsed_seconds = record.created - self.start_time
        record.elapsed_time = str(timedelta(seconds=int(elapsed_seconds))).rjust(8, "0")
        return super().format(record)

class _ElapsedColorFormatter(ColoredFormatter):

    def __init__(self, start_time: float):
        fmt = "%(log_color)s%(elapsed_time)s %(message)s"
        super().__init__(
            fmt=fmt,
            log_colors={
                "DEBUG": "cyan",
                "INFO": "green",
                "WARNING": "yellow",
                "ERROR": "red",
            }
        )
        self.start_time = start_time

    def format(self, record: logging.LogRecord) -> str:
        elapsed_seconds = record.created - self.start_time
        record.elapsed_time = str(timedelta(seconds=int(elapsed_seconds))).rjust(8, "0")
        return super().format(record)

class ElapsedLogger:

    def __init__(
            self, 
            filename: str = "log.log",
            path: str = ".",
            level: int = logging.DEBUG
    ) -> None:
        if not Path(path).is_dir():
            raise ValueError(f"ElapsedLogger path '{path}' does not exist")
        self.logger = logging.getLogger("elapsed")
        if getattr(self.logger, "_elapsed_configured", False):
            return  # already configured
        self.start_time = time.time()
        log_filename = os.path.join(path, filename)
        formatter = _ElapsedTimeFormatter(self.start_time, fmt="%(elapsed_time)s %(message)s")
        self.logger.setLevel(logging.DEBUG)
        self.logger.propagate = False
        self._file_logging_enabled = False
        self._file_handler = None
        console_handler = logging.StreamHandler()
        console_handler.setLevel(level)
        console_handler.setFormatter(_ElapsedColorFormatter(self.start_time))
        self.logger.addHandler(console_handler)
        self.logger._elapsed_configured = True

    def info(self, msg: str) -> None:
        self.logger.info(msg)

    def debug(self, msg: str) -> None:
        self.logger.debug(msg)

    def warning(self, msg: str) -> None:
        self.logger.warning(msg)

    def error(self, msg: str) -> None:
        self.logger.error(msg)

    def logging(self, onoff: bool) -> None:
        if onoff and not self._file_logging_enabled:
            if self._file_handler is None:
                log_filename = os.path.join(".", "log.log")  # or use self.path/self.filename if you store them
                self._file_handler = logging.FileHandler(log_filename)
                self._file_handler.setLevel(logging.DEBUG)
                self._file_handler.setFormatter(
                    _ElapsedTimeFormatter(self.start_time, fmt="%(elapsed_time)s %(message)s")
                )
            self.logger.addHandler(self._file_handler)
            self._file_logging_enabled = True
        elif not onoff and self._file_logging_enabled:
            self.logger.removeHandler(self._file_handler)
            self._file_handler.close()
            self._file_logging_enabled = False

    def set_log_file(self, path: str, filename: str) -> None:
        path = Path(path)
        if not path.is_dir():
            raise ValueError(f"ElapsedLogger path '{path}' does not exist")
        # Remove all file handlers
        for handler in list(self.logger.handlers):
            if isinstance(handler, logging.FileHandler):
                self.logger.removeHandler(handler)
                handler.close()
        # Add new file handler
        log_path = path / filename
        file_handler = logging.FileHandler(log_path)
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(_ElapsedTimeFormatter(self.start_time, fmt="%(elapsed_time)s %(message)s"))
        self.logger.addHandler(file_handler)

def get_logger() -> ElapsedLogger:
    global _logger_instance
    if _logger_instance is None:
        _logger_instance = ElapsedLogger()
    return _logger_instance

def assertlog(condition: bool, message: str = "assertion failed") -> None:
    logger: ElapsedLogger = get_logger()
    if not condition:
        logger.error(f"ASSERTION FAILED: {message}")
        raise AssertionError(message)
_logger_instance: ElapsedLogger | None = None
