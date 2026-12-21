import os
import random
import socket
import time

from flask import Flask, jsonify, request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

app = Flask(__name__)
VERSION = os.getenv("APP_VERSION", "dev")

REQUESTS = Counter(
    "http_requests_total", "Total HTTP requests", ["method", "path", "status"]
)
LATENCY = Histogram("http_request_duration_seconds", "Request latency", ["path"])


def route_name():
    # Use the route pattern, not the raw URL, to keep metric labels low-cardinality
    return request.url_rule.rule if request.url_rule else "unknown"


@app.before_request
def start_timer():
    request.start_time = time.perf_counter()


@app.after_request
def record_metrics(response):
    if request.path != "/metrics":
        LATENCY.labels(route_name()).observe(time.perf_counter() - request.start_time)
        REQUESTS.labels(request.method, route_name(), response.status_code).inc()
    return response


@app.route("/")
def index():
    return jsonify(
        message="Hello from devops-app", version=VERSION, host=socket.gethostname()
    )


@app.route("/health")
def health():
    return jsonify(status="okay")


@app.route("/work")
def work():
    # ERROR_RATE lets us simulate incidents later (Chapters 7 and 9)
    if random.random() < float(os.getenv("ERROR_RATE", "0")):
        return jsonify(error="simulated failure"), 500
    return jsonify(result="done")


@app.route("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}
