from fastapi import Request
import uuid

async def get_request_id(request: Request):
    """
    Dependency that retrieves or generates a unique Request ID.
    
    This ID is attached to the request state and used in logging to trace
    operations across the entire request lifecycle.
    """
    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    request.state.request_id = request_id
    return request_id
