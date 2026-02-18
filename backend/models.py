from pydantic import BaseModel
from typing import List, Optional

class Tag(BaseModel):
    name: str
    confidence: float

class Asset(BaseModel):
    id: str
    filename: str
    path: str
    dataset_id: str
    modality: str
    tags: List[str]
    summary: str

class Dataset(BaseModel):
    id: str
    name: str
    assets: List[str]
