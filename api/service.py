"""Lightweight REST JSON API router and stdlib HTTP server for SagarWatch-SAR."""

import json
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from api.store import ResultsStore
from shared.config import load_sensor_profiles
from shared.registry import DatasetRegistryStore


class ApiService:
    """Framework-agnostic JSON API handler for testing and HTTP serving."""

    def __init__(
        self,
        *,
        results_store: ResultsStore,
        registry_store: DatasetRegistryStore | None = None,
        sensor_profiles_path: str | Path = "configs/environmental_sensor_profiles.yaml",
    ) -> None:
        self.results_store = results_store
        self.registry_store = registry_store
        self.sensor_profiles_path = Path(sensor_profiles_path)

    def handle_get(self, path: str) -> tuple[int, dict[str, Any]]:
        clean_path = urlparse(path).path.rstrip("/") or "/"

        if clean_path == "/health":
            return HTTPStatus.OK, {
                "status": "ok",
                "service": "sagarwatch-sar",
                "scope": "civilian_environmental_research",
            }

        if clean_path == "/api/v1/sensors":
            if not self.sensor_profiles_path.is_file():
                return HTTPStatus.NOT_FOUND, {"error": "sensor_profiles_not_found"}
            registry = load_sensor_profiles(self.sensor_profiles_path)
            return HTTPStatus.OK, {
                "schema_version": registry.schema_version,
                "sensors": {
                    key: profile.model_dump(mode="json")
                    for key, profile in registry.sensors.items()
                },
            }

        if clean_path == "/api/v1/datasets":
            datasets = (
                [d.model_dump(mode="json") for d in self.registry_store.list_datasets()]
                if self.registry_store is not None
                else []
            )
            return HTTPStatus.OK, {"count": len(datasets), "datasets": datasets}

        if clean_path == "/api/v1/results":
            runs = [r.model_dump(mode="json") for r in self.results_store.list_runs()]
            return HTTPStatus.OK, {"count": len(runs), "results": runs}

        if clean_path.startswith("/api/v1/results/"):
            run_id = clean_path.removeprefix("/api/v1/results/")
            try:
                record = self.results_store.get_run(run_id)
            except ValueError:
                return HTTPStatus.BAD_REQUEST, {"error": "invalid_run_id"}
            except KeyError:
                return HTTPStatus.NOT_FOUND, {"error": "run_not_found"}
            return HTTPStatus.OK, record.model_dump(mode="json")

        return HTTPStatus.NOT_FOUND, {"error": "endpoint_not_found"}


def create_http_server(
    service: ApiService,
    *,
    host: str = "127.0.0.1",
    port: int = 8000,
) -> ThreadingHTTPServer:
    """Create a stdlib ThreadingHTTPServer backed by ApiService."""

    class _Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:  # noqa: N802
            status, payload = service.handle_get(self.path)
            body = json.dumps(payload, indent=2).encode("utf-8")
            self.send_response(int(status))
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
            return

    return ThreadingHTTPServer((host, port), _Handler)


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Start SagarWatch-SAR REST API server")
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--results-dir", default="outputs/pipeline/results")
    args = parser.parse_args()

    service = ApiService(results_store=ResultsStore(args.results_dir))
    server = create_http_server(service, host=args.host, port=args.port)
    print(f"SagarWatch-SAR API listening on http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.shutdown()


if __name__ == "__main__":
    main()
