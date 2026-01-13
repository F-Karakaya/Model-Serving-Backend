from app.workers.celery_app import celery_app
from app.api.schemas import JobResult, JobStatus
from app.model.batch_inference import process_batch_items
from app.utils.logging import logger
import time
from typing import List, Dict, Any

@celery_app.task(bind=True, name="process_batch_job")
def process_batch_job(self, inputs: List[List[float]]) -> Dict[str, Any]:
    """
    Celery task that executes batch inference asynchronously.
    
    Why Async?
    - Batch inference can take seconds or minutes.
    - Blocking the HTTP request loop would timeout clients and degrade server performance.
    - Workers can scale independently of the API server.
    
    Args:
        inputs: Validated list of input vectors.
        
    Returns:
        Dict containing the results and metadata.
    """
    job_id = self.request.id
    logger.info(f"Worker received job {job_id} with {len(inputs)} items.")
    
    # Update state to PROCESSING
    self.update_state(state=JobStatus.PROCESSING, meta={"progress": 0})

    try:
        # Heavylifting happens here
        start_time = time.time()
        results = process_batch_items(inputs)
        duration = time.time() - start_time
        
        logger.info(f"Job {job_id} completed in {duration:.2f}s")
        
        return {
            "job_id": job_id,
            "status": JobStatus.COMPLETED,
            "results": results,
            "completed_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        }
        
    except Exception as e:
        logger.error(f"Job {job_id} failed: {str(e)}")
        # Raise exception to let Celery handle retries or failure states
        raise
