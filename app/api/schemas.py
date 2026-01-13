from pydantic import BaseModel, Field, conlist
from typing import List, Optional, Union, Dict
from enum import Enum
from datetime import datetime

class ModelType(str, Enum):
    """
    Enumeration for supported model types.
    Allows the client to specify which model variant to use if multiple are available.
    """
    RESNET50 = "resnet50"
    MOBILENET = "mobilenet"

class PredictionRequest(BaseModel):
    """
    Schema for a single real-time inference request.
    
    Attributes:
        input_data (List[float]): Normalized input features vector.
        model_type (ModelType): The specific model architecture to use.
    """
    input_data: List[float] = Field(
        ..., 
        example=[0.1, 0.5, 0.2, 0.9], 
        description="A list of float numbers representing the input feature vector."
    )
    model_type: ModelType = Field(
        ModelType.RESNET50, 
        description="The model architecture to select for inference."
    )

class PredictionResponse(BaseModel):
    """
    Schema for a real-time inference response.
    
    Attributes:
        prediction_label (str): The predicted class label.
        confidence (float): The probability score of the prediction (0-1).
        processing_time_ms (float): Server-side processing time in milliseconds.
    """
    prediction_label: str = Field(..., description="The predicted class name.")
    confidence: float = Field(..., description="Confidence score between 0.0 and 1.0.")
    processing_time_ms: float = Field(..., description="Time taken for inference in milliseconds.")
    model_used: str = Field(..., description="Name of the model used.")

class BatchJobRequest(BaseModel):
    """
    Schema for submitting a large batch of inputs for asynchronous processing.
    
    Attributes:
        inputs (List[List[float]]): A list of feature vectors.
    """
    inputs: List[List[float]] = Field(
        ..., 
        description="A batch of feature vectors to be processed.",
        min_items=1,
        max_items=10000
    )

class JobStatus(str, Enum):
    """Enumeration of possible job states."""
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"

class BatchJobResponse(BaseModel):
    """
    Schema returned immediately after submitting a batch job.
    """
    job_id: str = Field(..., description="Unique identifier for tracking the batch job.")
    status: JobStatus = Field(..., description="Current status of the job.")
    message: str = Field(..., description="Human-readable message.")

class JobResult(BaseModel):
    """
    Schema for retrieving the results of a completed batch job.
    """
    job_id: str
    status: JobStatus
    results: Optional[List[Dict[str, Union[str, float]]]] = Field(
        None, 
        description="List of prediction results if job is completed."
    )
    created_at: Optional[str] = None
    completed_at: Optional[str] = None
