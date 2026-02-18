from typing import List, Tuple
import random
import uuid

# Mock AI / ML Services
# Simulating CLIP, Whisper, and FAISS functionality without heavy models

# In-memory "FAISS index"
# Maps ID -> Vector (simulated as text keywords for search)
_index = {}

def analyze_asset(filename: str) -> Tuple[str, List[str], str]:
    """
    Simulates AI analysis of a file.
    Returns: (modality, tags, description)
    """
    # Determine modality based on extension
    ext = filename.split('.')[-1].lower()
    if ext in ['jpg', 'jpeg', 'png']:
        modality = "image"
        tags = ["outdoor", "urban", "daytime", "vehicle", "traffic"] if random.random() > 0.5 else ["indoor", "office", "person", "computer"]
        summary = "A high-resolution image captured in likely urban setting."
    elif ext in ['mp3', 'wav']:
        modality = "audio"
        tags = ["speech", "English", "noise-cancelling"] if random.random() > 0.5 else ["music", "instrumental", "jazz"]
        summary = "Audio recording with clear speech segments."
    elif ext in ['mp4', 'mov']:
        modality = "video"
        tags = ["driving", "dashcam", "road", "scene"]
        summary = "Video footage from a forward-facing camera."
    elif ext in ['txt', 'csv', 'json']:
        modality = "text"
        tags = ["structured-data", "metadata", "logs"]
        summary = "Textual data containing logs or structured information."
    else:
        modality = "unknown"
        tags = ["unknown-format"]
        summary = "Unrecognized file format."
        
    return modality, tags, summary

def add_to_index(asset_id: str, content: List[str]):
    """
    Simulates adding an asset's content (tags + summary) to a vector index.
    """
    # Join all text content for simple keyword matching
    searchable_text = " ".join(content).lower()
    _index[asset_id] = searchable_text

def query_index(query: str) -> List[str]:
    """
    Simulates semantic search by returning asset IDs with matching keywords.
    In a real system, this would convert query to vector and search FAISS.
    """
    query_lower = query.lower()
    results = []
    
    # Simple keyword match scoring
    for asset_id, text in _index.items():
        if query_lower in text:
            results.append(asset_id)
            
    return results
