from fastapi import FastAPI, Request
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from starlette.responses import Response
import time

# Define Prometheus Metrics
REQUEST_COUNT = Counter(
    "api_request_count_total",
    "Total HTTP requests handled by the API Gateway",
    ["method", "endpoint", "http_status"]
)

REQUEST_LATENCY = Histogram(
    "api_request_latency_seconds",
    "HTTP request latency in seconds",
    ["method", "endpoint"]
)

ACTIVE_AGENTS = Counter(
    "active_agent_executions_total",
    "Total number of times an agent was executed",
    ["agent_name"]
)

class PrometheusMiddleware:
    """FastAPI Middleware to track API Latency and Request Counts."""
    async def __call__(self, request: Request, call_next):
        start_time = time.time()
        
        # Determine logical endpoint path (fallback to raw path if matching fails)
        route_path = request.url.path
        if request.scope.get("route"):
            route_path = request.scope["route"].path
            
        try:
            response = await call_next(request)
            status_code = response.status_code
        except Exception as e:
            status_code = 500
            raise e
        finally:
            latency = time.time() - start_time
            REQUEST_COUNT.labels(method=request.method, endpoint=route_path, http_status=status_code).inc()
            REQUEST_LATENCY.labels(method=request.method, endpoint=route_path).observe(latency)
            
        return response

def setup_metrics(app: FastAPI):
    """Mount the prometheus metrics endpoint onto the FastAPI app."""
    
    # Register Middleware
    from starlette.middleware.base import BaseHTTPMiddleware
    app.add_middleware(BaseHTTPMiddleware, dispatch=PrometheusMiddleware())
    
    @app.get("/metrics", tags=["Observability"])
    async def metrics():
        """Prometheus scrape endpoint for Grafana."""
        return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
