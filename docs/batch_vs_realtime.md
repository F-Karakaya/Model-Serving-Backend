# Batch vs. Real-Time Inference

Deciding between batch and real-time inference is a critical architectural decision in machine learning systems. This document explores the trade-offs.

## Real-Time Inference (Online)

**Definition**: The model processes input immediately upon request and returns the prediction in the same HTTP transaction.

**Characteristics**:
- **Latency Sensitivity**: Human-perceptible delays (>200ms) are unacceptable.
- **Concurrency**: High concurrency can saturate resources, leading to spikes in latency.
- **Use Cases**:
    - Face ID / Biometrics
    - Chatbots (LLM streaming)
    - Fraud Detection during transaction
    - Recommendation systems (Next Video)

**Architecture in this Repo**:
- Handled directly by `app/model/inference.py`.
- Optimized for single-item low overhead.

## Batch Inference (Offline)

**Definition**: Requests are collected and processed in groups (batches), often asynchronously. The client does not wait for the result immediately.

**Characteristics**:
- **Throughput Sensitivity**: Maximizing the number of records processed per second is more important than the latency of any single record.
- **Efficiency**: Allows for **Vectorization**. A GPU can process a batch of 32 images almost as fast as a single image, massively improving hardware utilization.
- **Use Cases**:
    - Nightly churn prediction for all users.
    - Classifying millions of images in a dataset.
    - Generating daily reports.

**Architecture in this Repo**:
- Handled by `app/workers/tasks.py` via Celery + Redis.
- Optimized for processing lists of lists (`List[List[float]]`).

## Summary Comparison

| Feature | Real-Time | Batch |
| :--- | :--- | :--- |
| **Priority** | Low Latency | High Throughput |
| **Invocation** | REST / gRPC | Cron / Queue / Trigger |
| **Hardware** | Provisioned for Peak Load | Provisioned for Average Load |
| **Cost** | Higher (idle resources) | Lower (high utilization) |
