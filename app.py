from fastapi import FastAPI, HTTPException, Request
from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
from fastapi.responses import Response
import time
import random
import logging
import uvicorn
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.jaeger.thrift import JaegerExporter
from opentelemetry.sdk.resources import SERVICE_NAME, Resource


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Setup tracing
trace.set_tracer_provider(
    TracerProvider(
        resource=Resource.create({SERVICE_NAME: "vibe-monitor"})
    )
)

jaeger_exporter = JaegerExporter(
    agent_host_name="jaeger",
    agent_port=6831,
)

trace.get_tracer_provider().add_span_processor(
    BatchSpanProcessor(jaeger_exporter)
)

tracer = trace.get_tracer(__name__)

app = FastAPI(title="Vibe Monitor")

# Prometheus metrics
REQUEST_COUNT = Counter(
    'http_requests_total', 
    'Total HTTP requests', 
    ['method', 'endpoint', 'status_code']
)

REQUEST_DURATION = Histogram(
    'http_request_duration_seconds', 
    'HTTP request duration in seconds',
    ['method', 'endpoint'],
    buckets=[0.1, 0.3, 0.5, 0.7, 1.0, 2.0, 5.0]
)

ACTIVE_REQUESTS = Gauge(
    'http_requests_active',
    'Active HTTP requests',
    ['endpoint']
)

ERROR_COUNT = Counter(
    'http_errors_total',
    'Total HTTP errors',
    ['endpoint', 'status_code']
)

@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    start_time = time.time()
    ACTIVE_REQUESTS.labels(endpoint=request.url.path).inc()
    
    # Start a span for this request
    with tracer.start_as_current_span(f"{request.method} {request.url.path}") as span:
        span.set_attribute("http.method", request.method)
        span.set_attribute("http.url", str(request.url))
        
        try:
            response = await call_next(request)

            duration = time.time() - start_time
            REQUEST_DURATION.labels(
                method=request.method,
                endpoint=request.url.path
            ).observe(duration)
            
            REQUEST_COUNT.labels(
                method=request.method,
                endpoint=request.url.path,
                status_code=response.status_code
            ).inc()
            
            span.set_attribute("http.status_code", response.status_code)
            span.set_attribute("http.duration", duration)
            
            return response
            
        except Exception as e:
            duration = time.time() - start_time
            ERROR_COUNT.labels(
                endpoint=request.url.path,
                status_code="500"
            ).inc()
            
            REQUEST_DURATION.labels(
                method=request.method,
                endpoint=request.url.path
            ).observe(duration)
            
            REQUEST_COUNT.labels(
                method=request.method,
                endpoint=request.url.path,
                status_code="500"
            ).inc()
            
            span.set_attribute("error", True)
            span.record_exception(e)
            raise e
        finally:
            ACTIVE_REQUESTS.labels(endpoint=request.url.path).dec()

@app.get("/")
async def root():
    """Health check endpoint"""
    logger.info("Health check requested")
    return {"message": "Service is running!", "status": "healthy"}

@app.get("/api/data")
async def get_data():
    """Main endpoint with simulated processing"""
    logger.info("Data request received")
    
    with tracer.start_as_current_span("data_processing") as span:
        processing_time = random.uniform(0.1, 1.0)
        time.sleep(processing_time)
        
        span.set_attribute("processing.time", processing_time)
        
        if random.random() < 0.15:
            logger.error("Simulated error occurred in data processing")
            span.set_attribute("error", True)
            raise HTTPException(status_code=500, detail="Internal server error")
        
        logger.info(f"Data processed successfully in {processing_time:.3f}s")
        
        return {
            "data": f"Sample data {random.randint(1, 1000)}",
            "processing_time": f"{processing_time:.3f}s",
            "timestamp": time.time()
        }

@app.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint"""
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)