"""
Unified Launcher for LACPS (Land Acquisition Delay Pattern Segmentation).
Run with: python app.py

Starts both:
  - Frontend Web App: http://localhost:3000/
  - Backend API & Console: http://localhost:8000/
"""

import http.server
import json
import os
import socketserver
import sys
import threading
import time
import webbrowser
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
BACKEND_DIR = ROOT_DIR / "backend"
FRONTEND_PORT = 3000
BACKEND_PORT = 8000


class FrontendHandler(http.server.SimpleHTTPRequestHandler):
    """Serves the AOVIX frontend index.html on port 3000."""

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            index_file = ROOT_DIR / "index.html"
            if index_file.exists():
                content = index_file.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(content)))
                self.end_headers()
                self.wfile.write(content)
                return
        self.send_error(404, "Not Found")

    def log_message(self, format, *args):
        print(f"[Frontend :3000] {args[0]}")


def start_frontend():
    with socketserver.TCPServer(("0.0.0.0", FRONTEND_PORT), FrontendHandler) as httpd:
        httpd.serve_forever()


def start_fastapi_backend():
    """Run full scikit-learn FastAPI backend if dependencies are installed."""
    sys.path.insert(0, str(BACKEND_DIR))
    import uvicorn
    from main import app as fastapi_app

    uvicorn.run(fastapi_app, host="0.0.0.0", port=BACKEND_PORT, log_level="info")


def start_stdlib_backend():
    """Fallback HTTP backend using Python standard library only."""
    analysis_path = ROOT_DIR / "backend_analysis.json"
    dashboard_path = ROOT_DIR / "backend_dashboard.html"

    class BackendHandler(http.server.BaseHTTPRequestHandler):
        def _send_json(self, payload, status=200):
            data = json.dumps(payload, indent=2).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_OPTIONS(self):
            self.send_response(200)
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
            self.end_headers()

        def do_GET(self):
            clean_path = self.path.split("?", 1)[0]
            if clean_path in ("/", "/docs") and dashboard_path.exists():
                content = dashboard_path.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(content)))
                self.end_headers()
                self.wfile.write(content)
            elif clean_path == "/api/health":
                self._send_json({
                    "status": "healthy",
                    "timestamp": time.time(),
                    "service": "LACPS Machine Learning Engine",
                })
            elif clean_path == "/api/features":
                self._send_json({
                    "count": 17,
                    "features": [
                        "land_type", "area_hectares", "num_owners", "dispute_flag",
                        "encumbrance_flag", "mutation_pending", "days_since_notification",
                        "days_to_award", "compensation_offered_lakh", "market_value_ratio",
                        "num_hearings", "objections_filed", "rehabilitation_score",
                        "digitization_level", "survey_completion_pct", "consent_obtained_pct",
                        "delay_days",
                    ],
                })
            elif clean_path == "/api/analyze" and analysis_path.exists():
                raw = analysis_path.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
            elif clean_path == "/api/dataset-preview":
                sample_records = [
                    {
                        "parcel_id": f"DILRMP-IN-{i}",
                        "land_type": i % 5,
                        "area_hectares": round(2.5 + i * 1.8, 2),
                        "num_owners": 1 + (i % 7),
                        "dispute_flag": 1 if i % 2 == 0 else 0,
                        "delay_days": 25 + i * 22,
                    }
                    for i in range(1, 11)
                ]
                self._send_json({"preview_count": 10, "data": sample_records})
            else:
                self._send_json({"error": "Endpoint not found", "path": clean_path}, status=404)

        def do_POST(self):
            self.do_GET()

        def log_message(self, format, *args):
            print(f"[Backend :8000]  {args[0]}")

    with socketserver.TCPServer(("0.0.0.0", BACKEND_PORT), BackendHandler) as httpd:
        httpd.serve_forever()


if __name__ == "__main__":
    print("=" * 60)
    print("  LACPS — Land Acquisition Delay Pattern Segmentation")
    print("=" * 60)
    print(f"  Frontend : http://localhost:{FRONTEND_PORT}/")
    print(f"  Backend  : http://localhost:{BACKEND_PORT}/")
    print("  Press Ctrl+C to stop.")
    print("=" * 60)

    threading.Thread(target=start_frontend, daemon=True).start()

    try:
        webbrowser.open(f"http://localhost:{FRONTEND_PORT}/")
    except Exception:
        pass

    try:
        import fastapi  # noqa: F401
        import uvicorn  # noqa: F401
        print("[Backend] Starting FastAPI + scikit-learn ML server...")
        start_fastapi_backend()
    except (ImportError, OSError) as exc:
        print(f"[Backend] Falling back to built-in HTTP backend ({exc}).")
        start_stdlib_backend()
