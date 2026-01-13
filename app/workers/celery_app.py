import os
from celery import Celery

# Celery Configuration
# Redis is used as both the broker (message queue) and backend (result storage).
# In production, these URLs should be securely managed via environment variables.

BROKER_URL = os.environ.get("CELERY_BROKER_URL", "redis://localhost:6379/0")
BACKEND_URL = os.environ.get("CELERY_RESULT_BACKEND", "redis://localhost:6379/0")

celery_app = Celery(
    "model_serving_worker",
    broker=BROKER_URL,
    backend=BACKEND_URL,
    include=["app.workers.tasks"]
)

# Optional configuration adjustments for reliability
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    # Acknowledge tasks only after late completion to prevent data loss on crash
    task_acks_late=True,
)

if __name__ == "__main__":
    celery_app.start()
