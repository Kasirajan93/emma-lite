"""
EMMA-Lite - Phase 13.7
API Metrics and Observability
"""

import time
from collections import defaultdict
from threading import Lock


# ---------------------------------------------------------
# Metrics storage
# ---------------------------------------------------------

_lock = Lock()

_metrics = {
    "total_requests": 0,
    "successful_requests": 0,
    "failed_requests": 0,
    "total_latency_ms": 0.0,
    "endpoints": defaultdict(int),
    "traces": [],
}


# ---------------------------------------------------------
# Record request
# ---------------------------------------------------------

def record_request(
    endpoint: str,
    latency_ms: float,
    success: bool = True,
):
    """
    Record one API request.
    """

    with _lock:

        _metrics["total_requests"] += 1

        if success:
            _metrics["successful_requests"] += 1
        else:
            _metrics["failed_requests"] += 1

        _metrics["total_latency_ms"] += latency_ms

        _metrics["endpoints"][endpoint] += 1


# ---------------------------------------------------------
# Record trace
# ---------------------------------------------------------

def record_trace(
    node: str,
    event: str,
    latency_ms: float = 0.0,
    details: dict | None = None,
):
    """
    Record one EMMA execution trace event.
    """

    with _lock:

        _metrics["traces"].append({
            "timestamp": time.time(),
            "node": node,
            "event": event,
            "latency_ms": round(latency_ms, 2),
            "details": details or {},
        })

        # Keep only the most recent 100 traces.
        if len(_metrics["traces"]) > 100:
            _metrics["traces"] = _metrics["traces"][-100:]


# ---------------------------------------------------------
# Get metrics
# ---------------------------------------------------------

def get_metrics():
    """
    Return a snapshot of current API metrics.
    """

    with _lock:

        total = _metrics["total_requests"]

        if total > 0:
            average_latency = (
                _metrics["total_latency_ms"] / total
            )
        else:
            average_latency = 0.0

        return {
            "total_requests": total,
            "successful_requests": _metrics[
                "successful_requests"
            ],
            "failed_requests": _metrics[
                "failed_requests"
            ],
            "average_latency_ms": round(
                average_latency,
                2,
            ),
            "endpoints": dict(
                _metrics["endpoints"]
            ),
            "traces": list(
                _metrics["traces"]
            ),
        }