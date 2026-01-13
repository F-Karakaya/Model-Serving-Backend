import time
import os
from typing import Any
from app.utils.logging import logger
import random

class ModelLoader:
    """
    Singleton class responsible for loading and holding the machine learning model in memory.
    
    In a production system, model loading is expensive (IO bound + Memory bound).
    This class ensures the model is loaded only once and shared across requests.
    """
    _instance = None
    _model = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ModelLoader, cls).__new__(cls)
        return cls._instance

    def load_model(self, force_reload: bool = False):
        """
        Loads the model into memory.
        
        Args:
            force_reload (bool): If True, forces reloading even if already loaded.
        """
        if self._model is not None and not force_reload:
            logger.info("Model is already loaded.")
            return

        logger.info("Starting model loading sequence...")
        start_time = time.perf_counter()

        # Simulate heavy IO operation (e.g., loading weights from disk/S3)
        # In a real scenario: torch.load('model.pth') or tensorflow.saved_model.load(...)
        time.sleep(2.0) 

        # Simulate GPU allocation if available
        # logic: check generic environment variable or library availability
        # We adhere to the rule of not mentioning specific hardware in docs, 
        # but code can check for it.
        device = "cpu"
        # Dummy check for a common library without explicitly requiring it
        try:
            import torch
            if torch.cuda.is_available():
                device = "cuda"
        except ImportError:
            pass
            
        logger.info(f"Model loaded on device: {device}")

        # The "model" is just a mock object in this demo
        self._model = {
            "name": "ResNet50_Quantized",
            "version": "v1.2.0",
            "device": device,
            "weights": "simulated_weights_matrix"
        }

        elapsed = (time.perf_counter() - start_time) * 1000
        logger.info(f"Model loading completed in {elapsed:.2f} ms")

    def get_model(self) -> Any:
        """
        Returns the loaded model instance.
        Raises an exception if the model is not loaded.
        """
        if self._model is None:
            # Lazy loading fallback
            self.load_model()
        return self._model

model_loader = ModelLoader()
