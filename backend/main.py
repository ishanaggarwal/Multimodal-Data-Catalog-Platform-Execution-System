from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
import shutil
import os
import uuid
from models import Asset, Dataset, Tag
from services import analyze_asset, add_to_index, query_index

app = FastAPI(title="Data Catalog Platform")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage for MVP
datasets = {}
assets = {}

DATA_DIR = "/Users/ishanaggarwal/data-catalog-platform/data"

@app.get("/")
async def root():
    return {"message": "Welcome to the Data Catalog API"}

@app.post("/ingest/{dataset_name}")
async def ingest_files(dataset_name: str, files: List[UploadFile] = File(...)):
    """Ingest files, run AI tagging, and index metadata."""
    dataset_id = str(uuid.uuid4())
    datasets[dataset_id] = {"name": dataset_name, "id": dataset_id, "assets": []}
    
    dataset_path = os.path.join(DATA_DIR, dataset_name)
    os.makedirs(dataset_path, exist_ok=True)
    
    results = []
    
    for file in files:
        file_path = os.path.join(dataset_path, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # Analysis (Mock AI)
        modality, tags, text_summary = analyze_asset(file.filename)
        
        asset_id = str(uuid.uuid4())
        asset = Asset(
            id=asset_id,
            filename=file.filename,
            path=file_path,
            dataset_id=dataset_id,
            modality=modality,
            tags=tags,
            summary=text_summary
        )
        
        assets[asset_id] = asset
        datasets[dataset_id]["assets"].append(asset_id)
        
        # Indexing (FAISS)
        add_to_index(asset_id, tags + [text_summary])
        
        results.append(asset)
        
    return {"dataset_id": dataset_id, "assets_processed": len(results), "details": results}

@app.get("/search")
async def search(query: str, modality: Optional[str] = None):
    """Semantic search for assets."""
    asset_ids = query_index(query)
    results = []
    for aid in asset_ids:
        if aid in assets:
            asset = assets[aid]
            if modality and asset.modality != modality:
                continue
            results.append(asset)
    return results

@app.get("/datasets")
async def list_datasets():
    return list(datasets.values())

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
