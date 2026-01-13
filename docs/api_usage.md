# API Usage Guide

This guide provides examples for interacting with the Model Serving API using `curl` and Python.

## Base URL
All API requests are made to:
`http://localhost:8000/api/v1`

---

## 1. Health Check
Verify the service is running.

**Request:**
```bash
curl -X GET http://localhost:8000/api/v1/health
```

**Response:**
```json
{
  "status": "healthy",
  "service": "model-serving-api"
}
```

---

## 2. Real-Time Inference
Get an immediate prediction for a single data point.

**Request:**
```bash
curl -X POST http://localhost:8000/api/v1/predict \
  -H "Content-Type: application/json" \
  -d '{
    "input_data": [0.1, 0.2, 0.3, 0.4],
    "model_type": "resnet50"
  }'
```

**Response:**
```json
{
  "prediction_label": "cat",
  "confidence": 0.95,
  "processing_time_ms": 75.32,
  "model_used": "ResNet50_Quantized"
}
```

---

## 3. Submit Batch Job
Submit a large list of items for asynchronous processing.

**Request:**
```bash
curl -X POST http://localhost:8000/api/v1/batch/submit \
  -H "Content-Type: application/json" \
  -d '{
    "inputs": [
        [0.1, 0.2, 0.3, 0.4],
        [0.5, 0.6, 0.7, 0.8],
        [0.9, 0.1, 0.2, 0.3]
    ]
  }'
```

**Response:**
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "PENDING",
  "message": "Batch job submitted successfully. Use /batch/status/{job_id} to check progress."
}
```

---

## 4. Check Batch Status
Poll the status of a submitted job.

**Request:**
```bash
curl -X GET http://localhost:8000/api/v1/batch/status/550e8400-e29b-41d4-a716-446655440000
```

**Processing Response:**
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "PROCESSING",
  "results": null
}
```

**Completed Response:**
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "COMPLETED",
  "results": [
    {"label": "cat", "confidence": 0.92},
    {"label": "dog", "confidence": 0.88},
    {"label": "person", "confidence": 0.99}
  ],
  "completed_at": "2023-10-27T10:00:00Z"
}
```
