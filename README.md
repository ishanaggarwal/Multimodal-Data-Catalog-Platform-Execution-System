<div align="center">

# 🌐 Multimodal Data Catalog Platform

### Execution System for Intelligent Dataset Management

[![Python 3.13+](https://img.shields.io/badge/Python-3.13%2B-3776ab?logo=python&logoColor=white)](https://python.org)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-success)](/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Status: MVP](https://img.shields.io/badge/Status-MVP%20Live-brightgreen)](/)

*A centralized data pipeline that **ingests**, **auto-classifies**, **tags**, and **catalogs** multimodal datasets (text, audio, video, image, LiDAR) — exposing a searchable, filterable catalog to internal teams and external clients.*

---

[**Live Demo**](#-quick-start) · [**Architecture**](#-architecture) · [**API Reference**](#-api-reference) · [**Roadmap**](#-roadmap)

</div>

---

## 📸 Screenshots

<table>
<tr>
<td width="50%">

**Dashboard View**
> Real-time stats — total assets, datasets, and modality breakdown at a glance.

</td>
<td width="50%">

**Browse & Search**
> Keyword search with modality filtering. Results ranked by relevance.

</td>
</tr>
<tr>
<td>

**Upload / Ingest**
> Drag-and-drop multi-file upload with automatic AI classification and tagging.

</td>
<td>

**Pipeline Demo**
> Animated step-by-step visualization of the auto-classification pipeline.

</td>
</tr>
</table>

---

## 🎯 Problem Statement

Organizations collecting large-scale multimodal data (autonomous driving, NLP, surveillance, geospatial) struggle with:

- **Scattered datasets** across folders, drives, and cloud buckets with no central index
- **Manual tagging** that doesn't scale — hours spent labeling modality, region, format
- **No discoverability** — clients and PMs can't search or preview available data
- **Quality gaps** — watermarks, low resolution, and policy violations slip through

This platform solves all four by automating ingestion → classification → indexing → catalog exposure in a single pipeline.

---

## ✨ Features

| Feature | Description |
|---|---|
| **🔄 Automated Ingestion** | Upload files via UI or API — the system detects modality and processes them instantly |
| **🤖 AI-Powered Tagging** | Simulated CLIP (images), Whisper (audio), LLM (text) analysis with production-ready architecture |
| **🔍 Semantic Search** | Keyword search across all metadata, tags, and summaries with relevance scoring |
| **📊 Quality Checks** | Automatic detection of low-resolution files, watermarks, and compliance flags |
| **🗂️ Multi-Modal Support** | Images, audio, video, text/CSV, LiDAR point clouds — all in one catalog |
| **📋 Client Request Flow** | Browse → Filter → Request curated subsets — with PM review workflow |
| **📈 Real-Time Dashboard** | Live stats on total assets, datasets, and per-modality counts |
| **🎬 Pipeline Visualization** | Interactive animated demo of the 6-stage processing pipeline |
| **🚀 Zero Dependencies** | Runs on pure Python 3.13 standard library — no `pip install` needed |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        CLIENT BROWSER                           │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────────┐   │
│  │Dashboard │  │Browse &  │  │Upload /  │  │Pipeline Demo │   │
│  │  View    │  │ Search   │  │ Ingest   │  │  Animation   │   │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └──────────────┘   │
│       │              │              │                            │
└───────┼──────────────┼──────────────┼────────────────────────────┘
        │   HTTP       │   REST API   │   Multipart Upload
        ▼              ▼              ▼
┌─────────────────────────────────────────────────────────────────┐
│                 PYTHON HTTP SERVER (:8000)                       │
│                                                                 │
│  ┌─────────────┐  ┌─────────────┐  ┌──────────────────────┐   │
│  │   Router    │  │ Static File │  │   CORS Middleware     │   │
│  │  (GET/POST) │  │   Server    │  │                      │   │
│  └──────┬──────┘  └─────────────┘  └──────────────────────┘   │
│         │                                                       │
│  ┌──────┴──────────────────────────────────────────────────┐   │
│  │                  API ENDPOINTS                           │   │
│  │  /api/health    /api/stats     /api/datasets            │   │
│  │  /api/assets    /api/search    /api/ingest/{name}       │   │
│  │  /api/asset/:id /api/request                            │   │
│  └──────┬──────────────────────────────────────────────────┘   │
│         │                                                       │
│  ┌──────▼──────┐  ┌──────────────┐  ┌──────────────────┐      │
│  │  AI Engine  │  │ Search Index │  │  Quality Checker  │      │
│  │ (Mock CLIP, │  │ (In-Memory   │  │  (Resolution,     │      │
│  │  Whisper,   │  │  Keyword +   │  │   Watermark,      │      │
│  │  LLM)       │  │  Scoring)    │  │   Compliance)     │      │
│  └─────────────┘  └──────────────┘  └──────────────────┘      │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              IN-MEMORY DATA STORES                       │  │
│  │  datasets{}    assets{}    search_index{}                │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              FILE SYSTEM STORAGE                          │  │
│  │         /data/{dataset_name}/{files}                      │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

### Processing Pipeline

```
📥 File Upload  →  🔍 Metadata Extract  →  🤖 AI Tagging  →  ✅ Quality Check  →  📊 FAISS Index  →  🗂️ Catalog Ready
     │                    │                      │                   │                    │                   │
  Multipart         Filename, ext,         CLIP (image)       Resolution OK?      Vector embed +       Searchable &
  form-data         size, folder           Whisper (audio)    Watermark scan      keyword index        browseable
                                           LLM (text)         Rule compliance
```

---

## 👥 Persona Workflows

### 1. Internal PM
> Aggregates datasets, triggers ingestion pipelines, reviews auto-tags, approves/rejects quality flags

### 2. Gig Worker
> Submits raw data via the upload portal, receives validation feedback, tracks submission status

### 3. Client
> Browses the catalog, filters by modality/region/format, previews samples, requests curated subsets

---

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| **Backend** | Python 3.13 `http.server` | REST API + static file serving |
| **Frontend** | Vanilla HTML/CSS/JS | Single-page app with 4 views |
| **AI (Mock)** | Rule-based classifiers | Simulates CLIP, Whisper, LLMs |
| **Search** | In-memory keyword scoring | Simulates FAISS semantic search |
| **Storage** | Local filesystem | File persistence in `/data/` |
| **Data Format** | JSON over HTTP | All API responses |

### Production Upgrade Path

| Current (MVP) | Production Target |
|---|---|
| Python `http.server` | **FastAPI** + Uvicorn |
| In-memory dicts | **PostgreSQL** + **Redis** cache |
| Keyword search | **FAISS** / **Elasticsearch** |
| Mock AI tags | **CLIP**, **Whisper**, **GPT-4** via LangChain |
| Local filesystem | **AWS S3** / **Azure Blob** |
| Single process | **Docker** + **Kubernetes** (AKS/EKS) |
| No auth | **OAuth 2.0** + API keys |
| No monitoring | **Prometheus** + **Grafana** |

---

## 🚀 Quick Start

### Prerequisites
- Python 3.13+ (that's literally it — zero pip dependencies)

### Run the Platform

```bash
# Clone the repository
git clone https://github.com/ishanaggarwal/Multimodal-Data-Catalog-Platform-Execution-System.git
cd Multimodal-Data-Catalog-Platform-Execution-System

# Start the server (seeds 4 sample assets automatically)
cd backend
python3 server.py
```

Open **http://localhost:8000** in your browser. Done.

### What You'll See

1. **Dashboard** loads with stats for 4 pre-seeded sample assets
2. Click **Browse & Search** → try searching "dashcam", "urban", "csv"
3. Click **Upload / Ingest** → drag in any files → watch them get auto-classified
4. Click **Pipeline Demo** → see the animated 6-stage processing visualization
5. Click **Request** on any card → submit a client request for review

---

## 📡 API Reference

All endpoints are served from `http://localhost:8000`.

### Health & Stats

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | Server health check + asset/dataset counts |
| `GET` | `/api/stats` | Modality breakdown and index size |

### Assets & Datasets

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/assets` | List all indexed assets |
| `GET` | `/api/datasets` | List all datasets |
| `GET` | `/api/asset/:id` | Get single asset by ID |

### Search

| Method | Endpoint | Parameters | Description |
|---|---|---|---|
| `GET` | `/api/search` | `query` (string), `modality` (optional: image\|audio\|video\|text\|lidar) | Search with keyword + modality filter |

### Ingestion

| Method | Endpoint | Body | Description |
|---|---|---|---|
| `POST` | `/api/ingest/{dataset_name}` | `multipart/form-data` with `files` field | Upload, classify, tag, and index files |

### Client Requests

| Method | Endpoint | Body | Description |
|---|---|---|---|
| `POST` | `/api/request` | JSON `{ asset_ids: [], note: "" }` | Submit a request for curated data |

### Example: Upload & Search

```bash
# Upload files
curl -F "files=@photo.jpg" -F "files=@audio.mp3" \
  http://localhost:8000/api/ingest/my-dataset

# Search
curl "http://localhost:8000/api/search?query=urban&modality=image"

# Request subset
curl -X POST http://localhost:8000/api/request \
  -H "Content-Type: application/json" \
  -d '{"asset_ids":["abc123"],"note":"500 urban images, no signage"}'
```

---

## 📁 Project Structure

```
data-catalog-platform/
├── backend/
│   ├── server.py           # Main server — API + frontend serving (zero deps)
│   ├── main.py             # FastAPI version (for production upgrade)
│   ├── models.py           # Pydantic data models (Asset, Dataset, Tag)
│   ├── services.py         # AI service layer (CLIP/Whisper/FAISS simulation)
│   └── requirements.txt    # Production dependencies (fastapi, faiss-cpu, etc.)
│
├── frontend/
│   └── index.html          # Single-page app — Dashboard, Search, Upload, Pipeline
│
├── data/
│   ├── sample_dataset/     # Pre-seeded test files (mp4, txt, jpg, mp3)
│   └── {user-datasets}/    # Uploaded datasets stored here
│
└── README.md
```

---

## 🔬 Supported File Types

| Modality | Extensions | AI Model (Simulated) |
|---|---|---|
| 🖼️ **Image** | `.jpg`, `.jpeg`, `.png`, `.bmp`, `.tiff`, `.webp` | CLIP |
| 🎵 **Audio** | `.mp3`, `.wav`, `.flac`, `.ogg`, `.aac` | Whisper |
| 🎬 **Video** | `.mp4`, `.mov`, `.avi`, `.mkv` | Frame analysis |
| 📄 **Text** | `.txt`, `.csv`, `.json`, `.xml`, `.tsv`, `.log` | LLM summarization |
| 📡 **LiDAR** | `.las`, `.laz`, `.pcd`, `.ply` | Point cloud parser |

---

## 🗺️ Roadmap

### Phase 1 — MVP (Current) ✅
- [x] Zero-dependency Python backend
- [x] Multipart file upload & ingestion
- [x] Mock AI auto-classification (CLIP/Whisper/LLM simulation)
- [x] Keyword search with relevance scoring
- [x] Quality flag detection (resolution, watermarks)
- [x] 4-view frontend (Dashboard, Browse, Upload, Pipeline)
- [x] Client request submission flow
- [x] Pre-seeded sample dataset
- [x] Pipeline visualization animation

### Phase 2 — Production Backend
- [ ] Migrate to FastAPI + Uvicorn
- [ ] PostgreSQL for persistent metadata
- [ ] Redis caching layer
- [ ] Docker containerization
- [ ] Real CLIP/Whisper model integration
- [ ] FAISS vector index for semantic search

### Phase 3 — Scale & Automate
- [ ] n8n workflow automation (ingestion triggers)
- [ ] Kubernetes deployment (AKS/EKS)
- [ ] Terraform infrastructure-as-code
- [ ] Prometheus + Grafana monitoring
- [ ] GitHub Actions CI/CD pipeline
- [ ] Retool admin dashboard for PM persona

### Phase 4 — Enterprise Features
- [ ] OAuth 2.0 + API key authentication
- [ ] Role-based access control (PM / Worker / Client)
- [ ] S3/Azure Blob object storage
- [ ] Elasticsearch for advanced full-text search
- [ ] Pricing overlay and download management
- [ ] Client-specific exclusion rules engine
- [ ] Batch export and dataset versioning

---

## 🏢 Inspired By

This platform is inspired by industry leaders in the AI data marketplace:

| Platform | Key Feature Borrowed |
|---|---|
| **Nexdata** | Off-the-shelf dataset catalog with industry filters |
| **Scale AI** | Data labeling pipeline automation |
| **Labelbox** | Multi-modal annotation workflows |
| **Hugging Face Datasets** | Searchable dataset hub with previews |
| **Roboflow** | Image dataset management and auto-tagging |

---

## ⚠️ Risks & Mitigations

| Risk | Mitigation |
|---|---|
| Ambiguous requirements | PRD with testable acceptance criteria |
| Data quality loss in pipeline | Automated QC flags (resolution, watermark detection) |
| Image/video scalability | Plan for GPU nodes and spot instances (Phase 3) |
| Dataset licensing/exclusivity | Compliance checks before repurposing |
| In-memory data loss on restart | Phase 2 adds PostgreSQL persistence |

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📜 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

<div align="center">

**Built with ❤️ and zero dependencies**

*From raw data chaos to structured, searchable, client-ready catalogs.*

</div>
