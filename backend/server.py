#!/usr/bin/env python3
"""
Data Catalog Platform — Zero-dependency backend server.
Uses only Python 3 standard library (http.server, json, cgi, uuid, os).
Serves the API AND the frontend from a single process on http://localhost:8000
"""

import http.server
import json
import os
import uuid
import random
import io
import re
import urllib.parse
import shutil
from http import HTTPStatus

# ────────────────────────────────────────────────────────────
# Configuration
# ────────────────────────────────────────────────────────────
PORT = 8000
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(BASE_DIR)
DATA_DIR = os.path.join(PROJECT_DIR, "data")
FRONTEND_DIR = os.path.join(PROJECT_DIR, "frontend")

# ────────────────────────────────────────────────────────────
# In-memory data stores  (reset on restart — fine for MVP)
# ────────────────────────────────────────────────────────────
datasets: dict = {}   # dataset_id -> {name, id, assets: [asset_id]}
assets: dict = {}     # asset_id   -> asset dict
search_index: dict = {}  # asset_id -> searchable text blob

# ────────────────────────────────────────────────────────────
# Mock AI Services
# ────────────────────────────────────────────────────────────
IMAGE_TAGS_A = ["outdoor", "urban", "daytime", "vehicle", "traffic", "road-sign", "pedestrian"]
IMAGE_TAGS_B = ["indoor", "office", "person", "computer", "desk", "lighting"]
AUDIO_TAGS_A = ["speech", "english", "clear", "interview", "noise-free"]
AUDIO_TAGS_B = ["music", "instrumental", "jazz", "ambient"]
VIDEO_TAGS   = ["driving", "dashcam", "road", "scene", "forward-camera", "highway"]
TEXT_TAGS     = ["structured-data", "metadata", "logs", "csv", "json-records"]
LIDAR_TAGS    = ["point-cloud", "3d-scan", "terrain", "urban-mapping"]

def analyze_asset(filename: str):
    """Simulate CLIP / Whisper / LLM analysis based on file extension."""
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext in ("jpg", "jpeg", "png", "bmp", "tiff", "webp"):
        modality = "image"
        tags = random.sample(IMAGE_TAGS_A, 4) if random.random() > 0.4 else random.sample(IMAGE_TAGS_B, 4)
        summary = f"Image file '{filename}' — CLIP auto-tagged as {tags[0]}/{tags[1]} scene."
    elif ext in ("mp3", "wav", "flac", "ogg", "aac"):
        modality = "audio"
        tags = random.sample(AUDIO_TAGS_A, 3) if random.random() > 0.4 else random.sample(AUDIO_TAGS_B, 3)
        summary = f"Audio file '{filename}' — Whisper detected {tags[0]} content."
    elif ext in ("mp4", "mov", "avi", "mkv"):
        modality = "video"
        tags = random.sample(VIDEO_TAGS, 4)
        summary = f"Video file '{filename}' — frame analysis indicates {tags[0]} footage."
    elif ext in ("txt", "csv", "json", "xml", "tsv", "log"):
        modality = "text"
        tags = random.sample(TEXT_TAGS, 3)
        summary = f"Text/data file '{filename}' — contains {tags[0]} records."
    elif ext in ("las", "laz", "pcd", "ply"):
        modality = "lidar"
        tags = random.sample(LIDAR_TAGS, 3)
        summary = f"LiDAR file '{filename}' — {tags[0]} data detected."
    else:
        modality = "other"
        tags = ["unknown-format"]
        summary = f"File '{filename}' — format not recognized, manual review needed."

    # Add extra "quality" annotations
    quality_flags = []
    if random.random() > 0.7:
        quality_flags.append("low-resolution")
    if random.random() > 0.8:
        quality_flags.append("possible-watermark")
    tags += quality_flags
    return modality, tags, summary, quality_flags


def add_to_index(asset_id: str, content_parts: list):
    search_index[asset_id] = " ".join(content_parts).lower()


def query_search_index(query: str):
    """Simple keyword search over indexed text (simulates FAISS semantic search)."""
    terms = query.lower().split()
    scored = []
    for aid, text in search_index.items():
        score = sum(1 for t in terms if t in text)
        if score > 0:
            scored.append((score, aid))
    scored.sort(key=lambda x: -x[0])
    return [aid for _, aid in scored]


# ────────────────────────────────────────────────────────────
# HTTP Request Handler
# ────────────────────────────────────────────────────────────
class CatalogHandler(http.server.SimpleHTTPRequestHandler):

    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "*")

    def _json_response(self, data, status=200):
        body = json.dumps(data, default=str).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self._cors()
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    # ── OPTIONS (CORS preflight) ──────────────────────────
    def do_OPTIONS(self):
        self.send_response(200)
        self._cors()
        self.end_headers()

    # ── GET routes ────────────────────────────────────────
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        qs = urllib.parse.parse_qs(parsed.query)

        # API routes
        if path == "/api/health":
            return self._json_response({"status": "ok", "assets_count": len(assets), "datasets_count": len(datasets)})

        if path == "/api/datasets":
            return self._json_response(list(datasets.values()))

        if path == "/api/assets":
            return self._json_response(list(assets.values()))

        if path == "/api/search":
            query = qs.get("query", [""])[0]
            modality = qs.get("modality", [None])[0]
            if query:
                ids = query_search_index(query)
            else:
                ids = list(assets.keys())
            results = []
            for aid in ids:
                if aid in assets:
                    a = assets[aid]
                    if modality and a["modality"] != modality:
                        continue
                    results.append(a)
            return self._json_response(results)

        if path.startswith("/api/asset/"):
            aid = path.split("/")[-1]
            if aid in assets:
                return self._json_response(assets[aid])
            return self._json_response({"error": "not found"}, 404)

        if path == "/api/stats":
            modalities = {}
            for a in assets.values():
                modalities[a["modality"]] = modalities.get(a["modality"], 0) + 1
            return self._json_response({
                "total_assets": len(assets),
                "total_datasets": len(datasets),
                "modalities": modalities,
                "index_size": len(search_index),
            })

        # ── Serve frontend files ─────────────────────────
        if path == "/" or path == "":
            path = "/index.html"

        file_path = os.path.join(FRONTEND_DIR, path.lstrip("/"))
        if os.path.isfile(file_path):
            self.send_response(200)
            # Determine content type
            if file_path.endswith(".html"):
                ct = "text/html"
            elif file_path.endswith(".css"):
                ct = "text/css"
            elif file_path.endswith(".js"):
                ct = "text/javascript"
            elif file_path.endswith(".json"):
                ct = "application/json"
            elif file_path.endswith(".png"):
                ct = "image/png"
            elif file_path.endswith(".jpg") or file_path.endswith(".jpeg"):
                ct = "image/jpeg"
            elif file_path.endswith(".svg"):
                ct = "image/svg+xml"
            else:
                ct = "application/octet-stream"
            self.send_header("Content-Type", ct)
            self._cors()
            with open(file_path, "rb") as f:
                content = f.read()
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)
            return

        self._json_response({"error": "not found"}, 404)

    # ── POST routes ───────────────────────────────────────
    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path.startswith("/api/ingest/"):
            dataset_name = path.split("/api/ingest/")[-1]
            dataset_name = urllib.parse.unquote(dataset_name)
            return self._handle_ingest(dataset_name)

        if path == "/api/request":
            return self._handle_request()

        self._json_response({"error": "not found"}, 404)

    def _handle_ingest(self, dataset_name: str):
        """Parse multipart upload, run mock AI analysis, index assets."""
        content_type = self.headers.get("Content-Type", "")
        if "multipart/form-data" not in content_type:
            return self._json_response({"error": "Expected multipart/form-data"}, 400)

        # Extract boundary from Content-Type header
        boundary = None
        for part in content_type.split(";"):
            part = part.strip()
            if part.startswith("boundary="):
                boundary = part.split("=", 1)[1].strip('"')
                break
        if not boundary:
            return self._json_response({"error": "No boundary in Content-Type"}, 400)

        # Read the full body
        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length)

        dataset_id = str(uuid.uuid4())
        dataset_dir = os.path.join(DATA_DIR, dataset_name)
        os.makedirs(dataset_dir, exist_ok=True)

        datasets[dataset_id] = {
            "id": dataset_id,
            "name": dataset_name,
            "asset_count": 0,
            "assets": [],
        }

        processed = []

        # Parse multipart body manually
        boundary_bytes = boundary.encode()
        parts = body.split(b"--" + boundary_bytes)

        for part in parts:
            part = part.strip()
            if not part or part == b"--":
                continue

            # Split headers from body at the double CRLF
            if b"\r\n\r\n" in part:
                header_section, file_data = part.split(b"\r\n\r\n", 1)
            elif b"\n\n" in part:
                header_section, file_data = part.split(b"\n\n", 1)
            else:
                continue

            # Strip trailing boundary markers from file_data
            if file_data.endswith(b"\r\n"):
                file_data = file_data[:-2]

            headers_text = header_section.decode("utf-8", errors="replace")

            # Extract filename from Content-Disposition
            filename_match = re.search(r'filename="([^"]+)"', headers_text)
            if not filename_match:
                continue

            filename = os.path.basename(filename_match.group(1))
            save_path = os.path.join(dataset_dir, filename)
            with open(save_path, "wb") as f:
                f.write(file_data)
            file_size = len(file_data)

            modality, tags, summary, quality_flags = analyze_asset(filename)
            asset_id = str(uuid.uuid4())

            asset = {
                "id": asset_id,
                "filename": filename,
                "path": save_path,
                "dataset_id": dataset_id,
                "dataset_name": dataset_name,
                "modality": modality,
                "tags": tags,
                "summary": summary,
                "quality_flags": quality_flags,
                "file_size_bytes": file_size,
            }

            assets[asset_id] = asset
            datasets[dataset_id]["assets"].append(asset_id)
            datasets[dataset_id]["asset_count"] += 1

            add_to_index(asset_id, tags + [summary, modality, filename, dataset_name])
            processed.append(asset)

        return self._json_response({
            "dataset_id": dataset_id,
            "dataset_name": dataset_name,
            "assets_processed": len(processed),
            "details": processed,
        })

    def _handle_request(self):
        """Client requests a curated subset."""
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length) if length else b"{}"
        try:
            req = json.loads(body)
        except json.JSONDecodeError:
            return self._json_response({"error": "invalid JSON"}, 400)

        request_id = str(uuid.uuid4())
        return self._json_response({
            "request_id": request_id,
            "status": "submitted",
            "message": f"Request received for {len(req.get('asset_ids', []))} assets. A PM will review shortly.",
            "details": req,
        })

    # Suppress noisy log lines
    def log_message(self, format, *args):
        print(f"[{self.log_date_time_string()}] {args[0] if args else ''}")


# ────────────────────────────────────────────────────────────
# Pre-seed: auto-ingest sample_dataset at startup
# ────────────────────────────────────────────────────────────
def seed_sample_data():
    sample_dir = os.path.join(DATA_DIR, "sample_dataset")
    if not os.path.isdir(sample_dir):
        return
    dataset_id = str(uuid.uuid4())
    datasets[dataset_id] = {"id": dataset_id, "name": "sample_dataset", "asset_count": 0, "assets": []}

    for fn in os.listdir(sample_dir):
        fp = os.path.join(sample_dir, fn)
        if not os.path.isfile(fp):
            continue
        modality, tags, summary, quality_flags = analyze_asset(fn)
        asset_id = str(uuid.uuid4())
        asset = {
            "id": asset_id,
            "filename": fn,
            "path": fp,
            "dataset_id": dataset_id,
            "dataset_name": "sample_dataset",
            "modality": modality,
            "tags": tags,
            "summary": summary,
            "quality_flags": quality_flags,
            "file_size_bytes": os.path.getsize(fp),
        }
        assets[asset_id] = asset
        datasets[dataset_id]["assets"].append(asset_id)
        datasets[dataset_id]["asset_count"] += 1
        add_to_index(asset_id, tags + [summary, modality, fn, "sample_dataset"])

    print(f"[SEED] Loaded {datasets[dataset_id]['asset_count']} sample assets.")


# ────────────────────────────────────────────────────────────
# Main
# ────────────────────────────────────────────────────────────
if __name__ == "__main__":
    seed_sample_data()
    server = http.server.HTTPServer(("0.0.0.0", PORT), CatalogHandler)
    print(f"\n{'='*60}")
    print(f"  Data Catalog Platform running on http://localhost:{PORT}")
    print(f"  API docs:    http://localhost:{PORT}/api/health")
    print(f"  Frontend:    http://localhost:{PORT}/")
    print(f"  Assets:      {len(assets)} indexed")
    print(f"{'='*60}\n")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down.")
        server.server_close()
