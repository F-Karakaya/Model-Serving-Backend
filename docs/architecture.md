# System Architecture

This document outlines the high-level design of the Model Serving Backend.

## Components

### 1. API Server (FastAPI)
- **Role**: Entry point for all HTTP traffic.
- **Responsibilities**:
    - Validates inputs using Pydantic schemas.
    - Handles **Real-Time** inference requests synchronously.
    - Offloads **Batch** inference requests to the worker queue.
- **Scaling**: Stateless; can be horizontally scaled behind a load balancer.

### 2. Task Broker (Redis)
- **Role**: Intermediate message queue.
- **Responsibilities**:
    - Stores batch job requests until a worker is available.
    - Acts as a result backend to store completed job data.
- **Durability**: Configured with RDB snapshotting to persist data to disk.

### 3. Asynchronous Workers (Celery)
- **Role**: Heavy-lifting background processors.
- **Responsibilities**:
    - Pick up jobs from Redis.
    - Load the model (shared memory or separate process).
    - Execute CPU/GPU-intensive inference logic.
- **Scaling**: Can be scaled independently of the API server based on queue depth.

## Request Flow Diagrams

### Real-Time Flow
```mermaid
sequenceDiagram
    participant Client
    participant API as FastAPI Server
    participant Model as Inference Engine

    Client->>API: POST /predict (Single Item)
    API->>Model: predict(input)
    Model-->>API: Result (Latency < 100ms)
    API-->>Client: 200 OK (Prediction)
```

### Batch Flow
```mermaid
sequenceDiagram
    participant Client
    participant API as FastAPI Server
    participant Redis as Redis Broker
    participant Worker as Celery Worker

    Client->>API: POST /batch/submit (1000 Items)
    API->>Redis: Push Job
    API-->>Client: 200 OK (Job ID)
    
    Loop Polling
        Client->>API: GET /batch/status/{id}
        API->>Redis: Check Status
        Redis-->>API: Status (PENDING/PROCESSING)
        API-->>Client: Status Update
    End

    Worker->>Redis: Pop Job
    Worker->>Worker: Process Batch (GPU/CPU)
    Worker->>Redis: Save Results (COMPLETED)

    Client->>API: GET /batch/status/{id}
    API->>Redis: Retrieve Results
    Redis-->>API: Data
    API-->>Client: 200 OK (Full Results)
```
