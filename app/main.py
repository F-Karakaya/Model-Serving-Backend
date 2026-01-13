from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
import time

from app.api.routes import router as api_router
from app.utils.logging import logger
from app.model.model_loader import model_loader

# Initialize metadata for OpenAPI
app = FastAPI(
    title="Model Serving System",
    description="Production-grade API for Real-time and Batch Inference",
    version="1.0.0"
)

@app.on_event("startup")
def startup_event():
    """
    Code to run when the server starts.
    We preload the model here (Warm Start) to avoid latency on the first request.
    """
    logger.info("Application starting up...")
    try:
        model_loader.load_model()
    except Exception as e:
        logger.critical(f"Failed to load model on startup: {e}")
        # In strictly high availability settings, we might want to crash if model fails,
        # or continue and try lazy loading.
        pass

@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """
    Middleware to log total request duration.
    """
    start_time = time.perf_counter()
    response = await call_next(request)
    process_time = time.perf_counter() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    """
    Custom handler for validation errors to provide cleaner logs.
    """
    logger.error(f"Validation error: {exc}")
    return JSONResponse(
         status_code=422,
         content={"detail": exc.errors(), "body": exc.body},
    )

# Register logical routes
app.include_router(api_router, prefix="/api/v1")

if __name__ == "__main__":
    # For local debugging
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
