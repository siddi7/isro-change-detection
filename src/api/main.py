"""FastAPI application for the ISRO Change Detection System."""
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel, Field

from ..core.bhoonidhi import BhoonidhiAuth, BhoonidhiClient
from ..core.config import settings

# Initialize FastAPI app
app = FastAPI(
    title="ISRO Change Detection API",
    description="API for detecting changes in satellite imagery from Bhoonidhi",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# OAuth2 scheme for token authentication
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# Pydantic models for request/response schemas
class CollectionInfo(BaseModel):
    """Schema for collection information."""
    id: str
    title: str
    description: Optional[str] = None
    temporal_extent: Optional[Dict[str, str]] = None
    spatial_extent: Optional[Dict] = None


class ItemInfo(BaseModel):
    """Schema for item information."""
    id: str
    collection: str
    properties: Dict
    assets: Dict
    bbox: List[float]
    geometry: Dict


class ChangeDetectionRequest(BaseModel):
    """Schema for change detection request."""
    collection_id: str
    before_date: str
    after_date: str
    bbox: List[float] = Field(..., min_items=4, max_items=4)
    max_cloud_cover: float = 20.0
    model_name: str = "unet"


class ChangeDetectionResult(BaseModel):
    """Schema for change detection result."""
    before_image: str
    after_image: str
    change_map: str
    stats: Dict
    metadata: Dict


# Dependency to get Bhoonidhi client
def get_bhoonidhi_client():
    """Dependency to get an authenticated Bhoonidhi client."""
    auth = BhoonidhiAuth(
        user_id=settings.BH_USER_ID,
        password=settings.BH_PASSWORD
    )
    return BhoonidhiClient(auth)


@app.get("/")
async def root():
    """Root endpoint with basic API information."""
    return {
        "name": "ISRO Change Detection API",
        "version": "0.1.0",
        "documentation": "/docs",
    }


@app.get("/collections", response_model=List[CollectionInfo])
async def list_collections(
    client: BhoonidhiClient = Depends(get_bhoonidhi_client)
):
    """List all available collections."""
    try:
        collections = client.get_collections()
        return [
            {
                "id": col["id"],
                "title": col.get("title", col["id"]),
                "description": col.get("description"),
                "temporal_extent": col.get("extent", {}).get("temporal", {}).get("interval", [None])[0],
                "spatial_extent": col.get("extent", {}).get("spatial", {}),
            }
            for col in collections
        ]
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch collections: {str(e)}"
        )


@app.get("/collections/{collection_id}", response_model=CollectionInfo)
async def get_collection(
    collection_id: str,
    client: BhoonidhiClient = Depends(get_bhoonidhi_client)
):
    """Get details of a specific collection."""
    try:
        collection = client.get_collection(collection_id)
        return {
            "id": collection["id"],
            "title": collection.get("title", collection["id"]),
            "description": collection.get("description"),
            "temporal_extent": collection.get("extent", {}).get("temporal", {}).get("interval", [None])[0],
            "spatial_extent": collection.get("extent", {}).get("spatial", {}),
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Collection {collection_id} not found: {str(e)}"
        )


@app.get("/collections/{collection_id}/items", response_model=List[ItemInfo])
async def list_collection_items(
    collection_id: str,
    limit: int = 10,
    bbox: Optional[str] = None,
    datetime: Optional[str] = None,
    client: BhoonidhiClient = Depends(get_bhoonidhi_client)
):
    """List items in a collection with optional filters."""
    try:
        filters = {}
        if bbox:
            filters["bbox"] = [float(coord) for coord in bbox.split(",")]
        if datetime:
            filters["datetime"] = datetime
            
        items = client.get_items(collection_id, limit=limit, **filters)
        return [
            {
                "id": item["id"],
                "collection": collection_id,
                "properties": item.get("properties", {}),
                "assets": item.get("assets", {}),
                "bbox": item.get("bbox"),
                "geometry": item.get("geometry", {}),
            }
            for item in items
        ]
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to fetch items: {str(e)}"
        )


@app.post("/detect-changes", response_model=ChangeDetectionResult)
async def detect_changes(
    request: ChangeDetectionRequest,
    client: BhoonidhiClient = Depends(get_bhoonidhi_client)
):
    """
    Perform change detection between two time periods.
    
    This endpoint will:
    1. Find images for the specified area and time range
    2. Download the required assets
    3. Preprocess the images
    4. Run change detection
    5. Return the results
    """
    try:
        # This is a placeholder for the actual implementation
        # In a real implementation, you would:
        # 1. Query for images in the date range
        # 2. Download the required assets
        # 3. Preprocess the images
        # 4. Run the change detection model
        # 5. Return the results
        
        # For now, return a mock response
        return {
            "before_image": "path/to/before.png",
            "after_image": "path/to/after.png",
            "change_map": "path/to/change_map.png",
            "stats": {
                "changed_area_km2": 12.5,
                "change_percentage": 8.2,
                "confidence": 0.87
            },
            "metadata": {
                "collection": request.collection_id,
                "before_date": request.before_date,
                "after_date": request.after_date,
                "bbox": request.bbox,
                "model_used": request.model_name,
                "processing_time_seconds": 42.5
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Change detection failed: {str(e)}"
        )


# Add health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}


# Add startup event to initialize resources
@app.on_event("startup")
async def startup_event():
    """Initialize resources when the application starts."""
    # Create necessary directories
    Path(settings.DATA_DIR).mkdir(parents=True, exist_ok=True)
    Path(settings.MODELS_DIR).mkdir(parents=True, exist_ok=True)
    Path(settings.CACHE_DIR).mkdir(parents=True, exist_ok=True)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.API_RELOAD,
        workers=settings.API_WORKERS
    )
