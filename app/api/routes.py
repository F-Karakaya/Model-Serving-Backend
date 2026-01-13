from fastapi import APIRouter, Depends, HTTPException, Request
from celery.result import AsyncResult
from typing import Any

from app.api.schemas import (
    PredictionRequest, PredictionResponse, 
    BatchJobRequest, BatchJobResponse, JobStatus, JobResult
)
from app.api.dependencies import get_request_id
from app.model.inference import InferenceEngine
from app.workers.tasks import process_batch_job
from app.utils.logging import logger

router = APIRouter()

@router.get("/health")
async def health_check():
    """
    Simple health check endpoint for load balancers (K8s/AWS).
    """
    return {"status": "healthy", "service": "model-serving-api"}

@router.post("/predict", response_model=PredictionResponse)
async def predict_realtime(
    request: Request,
    payload: PredictionRequest, 
    request_id: str = Depends(get_request_id)
):
    """
    Real-time inference endpoint.
    
    Blocking call: The client waits for the response.
    Suitable for: User interfaces, Critical path decision making.
    """
    logger.info(f"[{request_id}] Real-time inference request received.")
    
    try:
        response = InferenceEngine.predict(payload)
        return response
    except Exception as e:
        logger.error(f"Inference error: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal Model Error")

@router.post("/batch/submit", response_model=BatchJobResponse)
async def submit_batch_job(
    request: Request,
    payload: BatchJobRequest, 
    request_id: str = Depends(get_request_id)
):
    """
    Submits a batch inference job to the queue.
    
    Non-blocking: Returns a Job ID immediately.
    Suitable for: Offline processing, Bulk data analysis.
    """
    logger.info(f"[{request_id}] Submitting batch job with {len(payload.inputs)} items.")
    
    # Send task to Celery Broker
    task = process_batch_job.delay(payload.inputs)
    
    return BatchJobResponse(
        job_id=task.id,
        status=JobStatus.PENDING,
        message="Batch job submitted successfully. Use /batch/status/{job_id} to check progress."
    )

@router.get("/batch/status/{job_id}", response_model=JobResult)
async def get_batch_status(job_id: str):
    """
    Polls the status of a specific batch job.
    """
    task_result = AsyncResult(job_id)
    
    status = task_result.status
    result_data = None
    created_at = None
    completed_at = None

    # Map Celery status to API status
    if status == 'SUCCESS':
        api_status = JobStatus.COMPLETED
        # result() blocks if not ready, but checked status first.
        # task_result.result contains the return value of the function
        output = task_result.result
        if isinstance(output, dict):
            result_data = output.get("results")
            completed_at = output.get("completed_at")
    elif status == 'FAILURE':
        api_status = JobStatus.FAILED
    elif status in ['STARTED', 'RETRY']:
        api_status = JobStatus.PROCESSING
    else:
        api_status = JobStatus.PENDING

    return JobResult(
        job_id=job_id,
        status=api_status,
        results=result_data,
        completed_at=completed_at
    )
