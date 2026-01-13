import time
import functools
from typing import Callable, Any, Optional
from app.utils.logging import logger

class Timer:
    """
    Context manager for measuring execution time of a code block.
    
    Usage:
        with Timer("model_inference"):
             Model.predict(data)
    """
    def __init__(self, name: str = "operation"):
        self.name = name
        self.start_time: Optional[float] = None

    def __enter__(self):
        self.start_time = time.perf_counter()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.start_time is None:
            return
        elapsed_time = (time.perf_counter() - self.start_time) * 1000  # Convert to ms
        logger.info(f"{self.name} completed in {elapsed_time:.4f} ms")

def time_execution(func: Callable) -> Callable:
    """
    Decorator to log the execution time of a function.
    
    Useful for monitoring critical path performance (e.g., inference, database queries).
    
    Args:
        func (Callable): The function to wrap.
        
    Returns:
        Callable: The wrapped function with timing logic.
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs) -> Any:
        start_time = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            elapsed_time = (time.perf_counter() - start_time) * 1000  # ms
            logger.info(f"Function '{func.__name__}' execution time: {elapsed_time:.4f} ms")
    return wrapper
