import logging
import sys
import json
from typing import Any, Dict

class JsonFormatter(logging.Formatter):
    """
    Formatter that outputs JSON strings after parsing the LogRecord.
    
    This ensures that logs are machine-readable, which is essential for 
    production monitoring systems (e.g., ELK stack, Datadog, CloudWatch).
    """
    def format(self, record: logging.LogRecord) -> str:
        log_record: Dict[str, Any] = {
            "timestamp": self.formatTime(record, self.datefmt),
            "level": record.levelname,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
            "path": record.pathname
        }
        # Include extra fields if they exist
        if hasattr(record, "request_id"):
            log_record["request_id"] = record.request_id  # type: ignore

        return json.dumps(log_record)

def setup_logging(level: str = "INFO") -> logging.Logger:
    """
    Configures and returns the root logger with JSON formatting.
    
    Args:
        level (str): Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL).
    
    Returns:
        logging.Logger: The configured logger instance.
    """
    logger = logging.getLogger("model_serving_logger")
    logger.setLevel(level)

    # Clear existing handlers to avoid duplicate logs in some environments
    if logger.hasHandlers():
        logger.handlers.clear()

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    logger.addHandler(handler)
    
    return logger

# Singleton logger instance to be imported by other modules
logger = setup_logging()
