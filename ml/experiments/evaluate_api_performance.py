import argparse
import getpass
import json
import platform
import time

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import httpx
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]

REPORTS = ROOT / "ml" / "reports"


ENDPOINTS = [

    ("health", "/health"),

    ("memories", "/notes?limit=20"),

    ("conversations", "/conversations?limit=20&offset=0"),

    ("daily_briefing", "/briefing/daily"),

    ("reminders", "/reminders?limit=20"),

    ("due_reminders", "/reminders/due?limit=20"),
]


def authenticate(client):

    email = input("MEMORA account email: ").strip()

    password = getpass.getpass(
        "MEMORA password: "
    )

    response = client.post(
        "/auth/login",
        data={
            "username": email,
            "password": password,
        },
    )

    if response.status_code != 200:

        raise RuntimeError(
            f"Login failed: HTTP {response.status_code}"
        )

    token = response.json()["access_token"]

    client.headers.update({
        "Authorization": f"Bearer {token}",
    })

    print("Authentication successful.")


def measure(client, name, endpoint, scenario):

    started = time.perf_counter()

    status_code = None

    error = None

    response_bytes = 0

    try:

        response = client.get(endpoint)

        status_code = response.status_code

        response_bytes = len(response.content)

    except httpx.HTTPError as exc:

        error = type(exc).__name__

    latency_ms = (
        time.perf_counter() - started
    ) * 1000

    return {

        "endpoint": name,

        "scenario": scenario,

        "status_code": status_code,

        "success": (
            status_code is not None
            and 200 <= status_code < 300
        ),

        "latency_ms": round(latency_ms, 3),

        "response_bytes": response_bytes,

        "error": error,
    }


def summarize(rows, elapsed):

    successful = [
        row for row in rows
        if row["success"]
    ]

    latencies = [
        row["latency_ms"]
        for row in successful
    ]

    return {

        "requests": len(rows),

        "successful": len(successful),

        "failed": len(rows) - len(successful),

        "success_rate": (
            len(successful) / len(rows)
        ),

        "mean_latency_ms": (
            round(float(np.mean(latencies)), 3)
            if latencies else None
        ),

        "median_latency_ms": (
            round(float(np.median(latencies)), 3)
            if latencies else None
        ),

        "p95_latency_ms": (
            round(
                float(np.percentile(latencies, 95)),
                3,
            )
            if latencies else None
        ),

        "max_latency_ms": (
            round(float(np.max(latencies)), 3)
            if latencies else None
        ),

        "throughput_requests_per_second": round(
            len(rows) / elapsed,
            3,
        ),

        "elapsed_seconds": round(elapsed, 3),
    }


def run_endpoint(
    client,
    name,
    endpoint,
    repetitions,
    workers,
):

    rows = []

    summaries = []

    # WARM-UP

    warmup = measure(
        client,
        name,
        endpoint,
        "warmup",
    )

    if not warmup["success"]:

        print(
            f"Warm-up failed: {name} "
            f"HTTP={warmup['status_code']}"
        )

    # SEQUENTIAL REQUESTS

    started = time.perf_counter()

    sequential = [

        measure(
            client,
            name,
            endpoint,
            "sequential",
        )

        for _ in range(repetitions)
    ]

    elapsed = time.perf_counter() - started

    sequential_summary = {

        "endpoint": name,

        "scenario": "sequential",

        "workers": 1,

        **summarize(sequential, elapsed),
    }

    rows.extend(sequential)

    summaries.append(sequential_summary)

    # CONCURRENT REQUESTS

    started = time.perf_counter()

    with ThreadPoolExecutor(
        max_workers=workers
    ) as executor:

        concurrent = list(

            executor.map(

                lambda _: measure(
                    client,
                    name,
                    endpoint,
                    "concurrent",
                ),

                range(repetitions),
            )
        )

    elapsed = time.perf_counter() - started

    concurrent_summary = {

        "endpoint": name,

        "scenario": "concurrent",

        "workers": workers,

        **summarize(concurrent, elapsed),
    }

    rows.extend(concurrent)

    summaries.append(concurrent_summary)

    return rows, summaries


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--base-url",
        default="http://127.0.0.1:8000",
    )

    parser.add_argument(
        "--requests",
        type=int,
        default=10,
    )

    parser.add_argument(
        "--workers",
        type=int,
        default=3,
    )

    args = parser.parse_args()

    if args.requests < 1:

        parser.error(
            "--requests must be positive"
        )

    if not 1 <= args.workers <= 5:

        parser.error(
            "--workers must be between 1 and 5"
        )

    REPORTS.mkdir(
        parents=True,
        exist_ok=True,
    )

    all_rows = []

    all_summaries = []

    print("=" * 70)

    print("MEMORA API PERFORMANCE EVALUATION")

    print("=" * 70)

    with httpx.Client(

        base_url=args.base_url,

        timeout=30.0,

        limits=httpx.Limits(
            max_connections=5,
            max_keepalive_connections=5,
        ),

        trust_env=False,

    ) as client:

        health = client.get("/health")

        if health.status_code != 200:

            raise RuntimeError(
                "Backend health check failed"
            )

        authenticate(client)

        for name, endpoint in ENDPOINTS:

            print(f"\nBenchmarking: {name}")

            rows, summaries = run_endpoint(

                client,

                name,

                endpoint,

                args.requests,

                args.workers,
            )

            all_rows.extend(rows)

            all_summaries.extend(summaries)

            for summary in summaries:

                print(

                    f"{summary['scenario']} | "

                    f"success={summary['successful']}/"
                    f"{summary['requests']} | "

                    f"mean={summary['mean_latency_ms']} ms | "

                    f"p95={summary['p95_latency_ms']} ms"
                )

    output = {

        "environment": {
            "platform": platform.system(),
            "python": platform.python_version(),
            "processor": platform.processor(),
        },

        "configuration": {
            "requests_per_scenario": args.requests,
            "concurrent_workers": args.workers,
            "endpoint_count": len(ENDPOINTS),
        },

        "total_requests": len(all_rows),

        "successful_requests": sum(
            row["success"]
            for row in all_rows
        ),

        "failed_requests": sum(
            not row["success"]
            for row in all_rows
        ),

        "results": all_summaries,
    }

    pd.DataFrame(all_rows).to_csv(

        REPORTS / "api_performance_predictions.csv",

        index=False,
    )

    pd.DataFrame(all_summaries).to_csv(

        REPORTS / "api_performance_summary.csv",

        index=False,
    )

    (
        REPORTS / "api_performance_metrics.json"
    ).write_text(

        json.dumps(
            output,
            indent=4,
        ),

        encoding="utf-8",
    )

    print("\nAPI PERFORMANCE RESULTS")

    print("=" * 70)

    print(
        json.dumps(
            output,
            indent=4,
        )
    )

    print("\nReports saved:", REPORTS)


if __name__ == "__main__":

    main()