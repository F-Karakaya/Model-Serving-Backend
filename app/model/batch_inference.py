import time
import random
from typing import List, Dict, Any
from app.model.model_loader import model_loader
from app.utils.logging import logger

def process_batch_items(inputs: List[List[float]]) -> List[Dict[str, Any]]:
    """
    Processes a batch of inputs entirely on the CPU/GPU.
    
    Batch processing benefits from vectorization (processing N items in parallel),
    significantly increasing throughput compared to N serial requests.
    
    Args:
        inputs: List of feature vectors.
        
    Returns:
        List of result dictionaries.
    """
    model = model_loader.get_model()
    batch_size = len(inputs)
    logger.info(f"Starting batch inference for {batch_size} items.")

    # Simulate batch optimization:
    # 100 items might take only 4x the time of 1 item, not 100x.
    overhead_per_item = 0.005 # 5ms instead of 50ms
    # Total time = Base Overhead + (N * Small Overhead)
    process_time = 0.2 + (batch_size * overhead_per_item)
    
    time.sleep(process_time)

    results = []
    labels = ["cat", "dog", "car", "bicycle", "person"]
    
    for _ in inputs:
        # In a real system, this loop wouldn't exist; 
        # the model would return a tensor of shape (N, classes).
        results.append({
            "label": random.choice(labels),
            "confidence": round(random.uniform(0.7, 0.99), 4)
        })

    logger.info(f"Batch inference completed. Count: {batch_size}")
    return results
