import json
import time
import uuid
from typing import Callable
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware


class LoggingMiddleware(BaseHTTPMiddleware):
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        request_id = str(uuid.uuid4())
        start_time = time.time()
        user_id = None
        request_body = None
        if request.method in ["POST", "PUT", "DELETE", "PATCH"]:
            try:
                body = await request.json()
                if "password" in body:
                    body["password"] = "******"
                if "token" in body:
                    body["token"] = "******"
                request_body = body
            except:
                request_body = None
        
        response = await call_next(request)
        
        duration_ms = round((time.time() - start_time) * 1000, 2)
        
        log_entry = {
            "request_id": request_id,
            "method": request.method,
            "endpoint": request.url.path,
            "status_code": response.status_code,
            "duration_ms": duration_ms,
            "user_id": user_id,
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        
        if request_body is not None:
            log_entry["request_body"] = request_body
        
        print(json.dumps(log_entry, ensure_ascii=False), flush=True)
        
        response.headers["X-Request-Id"] = request_id
        
        return response