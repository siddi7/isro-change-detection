"""Streamlit web interface for the ISRO Change Detection System."""
import os
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import folium
import numpy as np
import pandas as pd
import requests
import streamlit as st
from folium.plugins import Draw
from streamlit_folium import st_folium

from src.core.config import settings

# Page configuration
st.set_page_config(
    page_title="ISRO Change Detection",
    page_icon="🛰️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main .block-container {
        padding-top: 2rem;
        max-width: 1400px;
    }
    .stButton>button {
        width: 100%;
    }
    .stProgress > div > div > div > div {
        background-color: #4CAF50;
    }
    .stAlert {
        border-radius: 0.5rem;
    }
    </style>
""", unsafe_allow_html=True)

# Constants
API_BASE_URL = f"http://{settings.API_HOST}:{settings.API_PORT}"
DEFAULT_MAP_CENTER = [settings.DEFAULT_MAP_CENTER_LAT, settings.DEFAULT_MAP_CENTER_LON]
DEFAULT_MAP_ZOOM = settings.DEFAULT_MAP_ZOOM

# Session state
if 'bbox' not in st.session_state:
    st.session_state.bbox = None
if 'selected_collection' not in st.session_state:
    st.session_state.selected_collection = None
if 'before_date' not in st.session_state:
    st.session_state.before_date = datetime.now() - timedelta(days=365)
if 'after_date' not in st.session_state:
    st.session_state.after_date = datetime.now()


def get_collections() -> List[Dict]:
    """Fetch available collections from the API."""
    try:
        response = requests.get(f"{API_BASE_URL}/collections")
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Failed to fetch collections: {e}")
        return []


def get_collection_items(collection_id: str, bbox: List[float] = None) -> List[Dict]:
    """Fetch items for a specific collection."""
    try:
        params = {"limit": 100}
        if bbox:
            params["bbox"] = ",".join(map(str, bbox))
        
        response = requests.get(
            f"{API_BASE_URL}/collections/{collection_id}/items",
            params=params
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Failed to fetch items: {e}")
        return []


def run_change_detection(params: Dict) -> Dict:
    """Run change detection with the given parameters."""
    try:
        response = requests.post(
            f"{API_BASE_URL}/detect-changes",
            json=params
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        st.error(f"Change detection failed: {e}")
        return None


def create_map(center: List[float] = None, zoom: int = None, draw_options: Dict = None) -> folium.Map:
    """Create a Folium map with drawing tools."""
    if center is None:
        center = DEFAULT_MAP_CENTER
    if zoom is None:
        zoom = DEFAULT_MAP_ZOOM
    if draw_options is None:
        draw_options = {
            'rectangle': {
                'shapeOptions': {
                    'color': '#3388ff',
                    'fillColor': '#3388ff',
                    'fillOpacity': 0.1
                }
            },
            'polygon': False,
            'circle': False,
            'polyline': False,
            'marker': False,
            'circlemarker': False
        }

    m = folium.Map(
        location=center,
        zoom_start=zoom,
        tiles='https://mt1.google.com/vt/lyrs=s&x={x}&y={y}&z={z}',
        attr='Google Satellite',
        control_scale=True
    )
    
    # Add drawing tools
    Draw(
        export=False,
        position='topleft',
        draw_options=draw_options
    ).add_to(m)
    
    return m


def main():
    """Main application function."""
    st.title("🛰️ ISRO Change Detection System")
    st.markdown("---")
    
    # Sidebar
    with st.sidebar:
        st.header("Settings")
        
        # Collection selection
        st.subheader("Data Source")
        collections = get_collections()
        collection_options = {c["id"]: c["title"] for c in collections}
        selected_collection = st.selectbox(
            "Select Collection",
            options=list(collection_options.keys()),
            format_func=lambda x: collection_options[x],
            index=0
        )
        
        # Date range selection
        st.subheader("Time Range")
        col1, col2 = st.columns(2)
        with col1:
            before_date = st.date_input(
                "Before Date",
                value=st.session_state.before_date,
                max_value=datetime.now()
            )
        with col2:
            after_date = st.date_input(
                "After Date",
                value=st.session_state.after_date,
                max_value=datetime.now()
            )
        
        # Analysis parameters
        st.subheader("Analysis Parameters")
        max_cloud_cover = st.slider(
            "Maximum Cloud Cover (%)",
            min_value=0,
            max_value=100,
            value=20,
            step=5
        )
        
        model_options = {
            "unet": "U-Net",
            "resunet": "Residual U-Net",
            "siamese": "Siamese Network"
        }
        selected_model = st.selectbox(
            "Change Detection Model",
            options=list(model_options.keys()),
            format_func=lambda x: model_options[x],
            index=0
        )
        
        # Run analysis button
        run_analysis = st.button("Run Change Detection", type="primary")
    
    # Main content
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Map")
        st.markdown("Draw a rectangle on the map to select the area of interest.")
        
        # Create map
        m = create_map()
        
        # Display map and get drawing data
        map_data = st_folium(m, width=700, height=500)
        
        # Process drawing data
        if map_data.get("all_drawings"):
            for drawing in map_data["all_drawings"]:
                if drawing.get("geometry", {}).get("type") == "Polygon":
                    coords = drawing["geometry"]["coordinates"][0]
                    lats = [c[1] for c in coords]
                    lons = [c[0] for c in coords]
                    bbox = [min(lats), min(lons), max(lats), max(lons)]
                    st.session_state.bbox = bbox
                    
                    # Add rectangle to map
                    folium.Rectangle(
                        bounds=[[min(lats), min(lons)], [max(lats), max(lons)]],
                        color='#ff7800',
                        fill=True,
                        fill_color='#ffff00',
                        fill_opacity=0.1
                    ).add_to(m)
    
    with col2:
        st.subheader("Results")
        
        if run_analysis and st.session_state.bbox:
            with st.spinner("Running change detection..."):
                # Prepare parameters
                params = {
                    "collection_id": selected_collection,
                    "before_date": before_date.isoformat(),
                    "after_date": after_date.isoformat(),
                    "bbox": st.session_state.bbox,
                    "max_cloud_cover": max_cloud_cover,
                    "model_name": selected_model
                }
                
                # Run change detection
                result = run_change_detection(params)
                
                if result:
                    st.success("Analysis completed successfully!")
                    
                    # Display results
                    st.subheader("Change Detection Results")
                    
                    # Show before/after comparison
                    col1, col2 = st.columns(2)
                    with col1:
                        st.image(result["before_image"], caption="Before", use_column_width=True)
                    with col2:
                        st.image(result["after_image"], caption="After", use_column_width=True)
                    
                    # Show change map
                    st.image(result["change_map"], caption="Change Map", use_column_width=True)
                    
                    # Show statistics
                    st.subheader("Statistics")
                    stats = result["stats"]
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Changed Area", f"{stats['changed_area_km2']:.2f} km²")
                    with col2:
                        st.metric("Change Percentage", f"{stats['change_percentage']:.1f}%")
                    with col3:
                        st.metric("Confidence", f"{stats['confidence']*100:.1f}%")
                    
                    # Add download button for results
                    st.download_button(
                        label="Download Results",
                        data=json.dumps(result, indent=2),
                        file_name=f"change_detection_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                        mime="application/json"
                    )
        elif run_analysis and not st.session_state.bbox:
            st.warning("Please draw a rectangle on the map to select the area of interest.")
        else:
            st.info("Draw a rectangle on the map and click 'Run Change Detection' to start analysis.")


if __name__ == "__main__":
    main()
