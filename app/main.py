import logging
import os
import random
import time
from typing import Dict

import requests
from fastapi import FastAPI, HTTPException

from opentelemetry import trace
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.requests import RequestsInstrumentor
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter


SERVICE_NAME = os.getenv("DD_SERVICE", "checkout-api")
ENVIRONMENT = os.getenv("DD_ENV", "lab")
SERVICE_VERSION = os.getenv("DD_VERSION", "1.0.0")
OTLP_ENDPOINT = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://host.docker.internal:4318")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s level=%(levelname)s service=%(name)s message=%(message)s"
)

logger = logging.getLogger(SERVICE_NAME)

resource = Resource.create({
    "service.name": SERVICE_NAME,
    "deployment.environment": ENVIRONMENT,
    "service.version": SERVICE_VERSION,
})

trace_provider = TracerProvider(resource=resource)
trace.set_tracer_provider(trace_provider)

span_exporter = OTLPSpanExporter(
    endpoint=f"{OTLP_ENDPOINT}/v1/traces"
)
trace_provider.add_span_processor(BatchSpanProcessor(span_exporter))

tracer = trace.get_tracer(__name__)

app = FastAPI(title="Datadog SRE Lab API")

FastAPIInstrumentor.instrument_app(app)
RequestsInstrumentor().instrument()


@app.get("/health")
def health() -> Dict[str, str]:
    logger.info("health_check_ok")
    return {
        "status": "ok",
        "service": SERVICE_NAME,
        "env": ENVIRONMENT,
        "version": SERVICE_VERSION,
    }


@app.get("/orders")
def orders() -> Dict[str, object]:
    with tracer.start_as_current_span("list_orders"):
        time.sleep(random.uniform(0.05, 0.25))
        logger.info("orders_listed")
        return {
            "orders": [
                {"id": 1, "status": "created"},
                {"id": 2, "status": "paid"},
            ]
        }


@app.post("/payment")
def payment() -> Dict[str, object]:
    with tracer.start_as_current_span("process_payment"):
        delay = random.uniform(0.1, 0.8)
        time.sleep(delay)

        if random.random() < 0.25:
            logger.error("payment_failed reason=simulated_provider_timeout")
            raise HTTPException(
                status_code=500,
                detail="simulated_provider_timeout"
            )

        logger.info("payment_success")
        return {
            "status": "success",
            "processing_time_seconds": round(delay, 3)
        }


@app.get("/slow")
def slow() -> Dict[str, str]:
    with tracer.start_as_current_span("slow_dependency"):
        delay = random.uniform(1.5, 3.5)
        time.sleep(delay)
        logger.warning("slow_response delay_seconds=%s", round(delay, 3))
        return {
            "status": "slow_response",
            "delay_seconds": str(round(delay, 3))
        }


@app.get("/error")
def error() -> Dict[str, str]:
    logger.error("forced_error endpoint=/error")
    raise HTTPException(
        status_code=500,
        detail="simulated_error"
    )


@app.get("/external")
def external() -> Dict[str, object]:
    with tracer.start_as_current_span("external_http_call"):
        response = requests.get("https://httpbin.org/status/200", timeout=5)
        logger.info("external_call status_code=%s", response.status_code)
        return {
            "status": "ok",
            "external_status_code": response.status_code
        }
