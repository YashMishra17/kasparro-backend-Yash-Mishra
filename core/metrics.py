from prometheus_client import Counter, start_http_server
from fastapi import FastAPI

etl_runs_total = Counter("etl_runs_total", "Total ETL runs")


def setup_metrics(app: FastAPI):
    @app.on_event("startup")
    def start_prometheus():
        start_http_server(8001)
