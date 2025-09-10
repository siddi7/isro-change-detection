"""Bhoonidhi API client for accessing satellite imagery and metadata."""
import os
import json
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Union

import requests
from pydantic import BaseModel, Field
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Constants
BASE_URL = "https://bhoonidhi-api.nrsc.gov.in"
TOKEN_ENDPOINT = f"{BASE_URL}/auth/token"
LOGOUT_ENDPOINT = f"{BASE_URL}/auth/logout"
COLLECTIONS_ENDPOINT = f"{BASE_URL}/data/collections"


class BhoonidhiAuth(BaseModel):
    """Authentication model for Bhoonidhi API."""
    user_id: str = Field(..., description="Bhoonidhi user ID")
    password: str = Field(..., description="Bhoonidhi password")
    access_token: Optional[str] = Field(None, description="JWT access token")
    refresh_token: Optional[str] = Field(None, description="JWT refresh token")
    token_expiry: Optional[datetime] = Field(None, description="Token expiry timestamp")


class BhoonidhiClient:
    """Client for interacting with the Bhoonidhi API."""

    def __init__(self, auth: BhoonidhiAuth):
        """Initialize the Bhoonidhi client with authentication.

        Args:
            auth: BhoonidhiAuth object containing user credentials
        """
        self.auth = auth
        self.session = self._create_session()
        self._authenticate()

    def _create_session(self) -> requests.Session:
        """Create a requests session with retry logic.

        Returns:
            requests.Session: Configured session object
        """
        session = requests.Session()
        retry_strategy = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "PUT", "DELETE", "OPTIONS", "TRACE", "POST"]
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("https://", adapter)
        return session

    def _is_token_valid(self) -> bool:
        """Check if the current access token is still valid.

        Returns:
            bool: True if token is valid, False otherwise
        """
        if not self.auth.access_token or not self.auth.token_expiry:
            return False
        return datetime.utcnow() < self.auth.token_expiry - timedelta(minutes=5)

    def _authenticate(self) -> None:
        """Authenticate with the Bhoonidhi API and store tokens."""
        if self._is_token_valid():
            return

        headers = {
            "Content-Type": "application/json",
            "accept": "application/json"
        }
        
        # If we have a refresh token, try to use it first
        if self.auth.refresh_token and self.auth.token_expiry and datetime.utcnow() < self.auth.token_expiry + timedelta(days=1):
            try:
                payload = {
                    "userId": self.auth.user_id,
                    "refresh_token": self.auth.refresh_token,
                    "grant_type": "refresh_token"
                }
                response = self.session.post(TOKEN_ENDPOINT, json=payload, headers=headers)
                response.raise_for_status()
                self._update_auth(response.json())
                return
            except Exception as e:
                logger.warning(f"Failed to refresh token: {e}")
                # Fall through to password authentication

        # Password-based authentication
        payload = {
            "userId": self.auth.user_id,
            "password": self.auth.password,
            "grant_type": "password"
        }
        
        try:
            response = self.session.post(TOKEN_ENDPOINT, json=payload, headers=headers)
            response.raise_for_status()
            self._update_auth(response.json())
        except requests.exceptions.RequestException as e:
            logger.error(f"Authentication failed: {e}")
            raise

    def _update_auth(self, token_data: Dict) -> None:
        """Update authentication tokens from the API response.

        Args:
            token_data: Dictionary containing token information from the API
        """
        self.auth.access_token = token_data["access_token"]
        self.auth.refresh_token = token_data["refresh_token"]
        # Set expiry time (subtract 5 minutes as a buffer)
        expires_in = token_data.get("expires_in", 1200)  # Default 20 minutes
        self.auth.token_expiry = datetime.utcnow() + timedelta(seconds=expires_in - 300)

    def _get_headers(self) -> Dict[str, str]:
        """Get headers for API requests with authentication.

        Returns:
            Dict[str, str]: Request headers with authentication
        """
        self._authenticate()  # Ensure token is valid
        return {
            "Authorization": f"Bearer {self.auth.access_token}",
            "Content-Type": "application/json",
            "accept": "application/json"
        }

    def get_collections(self) -> List[Dict]:
        """Get a list of available collections.

        Returns:
            List[Dict]: List of collection metadata
        """
        try:
            response = self.session.get(
                COLLECTIONS_ENDPOINT,
                headers=self._get_headers()
            )
            response.raise_for_status()
            return response.json()["collections"]
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to fetch collections: {e}")
            raise

    def get_collection(self, collection_id: str) -> Dict:
        """Get details of a specific collection.

        Args:
            collection_id: ID of the collection to retrieve

        Returns:
            Dict: Collection metadata
        """
        try:
            response = self.session.get(
                f"{COLLECTIONS_ENDPOINT}/{collection_id}",
                headers=self._get_headers()
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to fetch collection {collection_id}: {e}")
            raise

    def get_items(self, collection_id: str, limit: int = 10, **filters) -> List[Dict]:
        """Get items from a collection with optional filters.

        Args:
            collection_id: ID of the collection to query
            limit: Maximum number of items to return
            **filters: Additional query parameters (e.g., bbox, datetime)

        Returns:
            List[Dict]: List of item metadata
        """
        params = {"limit": limit, **filters}
        try:
            response = self.session.get(
                f"{COLLECTIONS_ENDPOINT}/{collection_id}/items",
                headers=self._get_headers(),
                params=params
            )
            response.raise_for_status()
            return response.json()["features"]
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to fetch items from collection {collection_id}: {e}")
            raise

    def download_asset(self, url: str, output_path: Union[str, Path]) -> Path:
        """Download an asset from a URL to the specified path.

        Args:
            url: URL of the asset to download
            output_path: Local path to save the downloaded file

        Returns:
            Path: Path to the downloaded file
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            with self.session.get(url, headers=self._get_headers(), stream=True) as r:
                r.raise_for_status()
                with open(output_path, 'wb') as f:
                    for chunk in r.iter_content(chunk_size=8192):
                        f.write(chunk)
            return output_path
        except Exception as e:
            logger.error(f"Failed to download asset from {url}: {e}")
            if output_path.exists():
                output_path.unlink()
            raise

    def logout(self) -> None:
        """Log out and revoke the current session."""
        if not self.auth.refresh_token:
            return
            
        try:
            headers = {
                "Authorization": f"Bearer {self.auth.refresh_token}",
                "Content-Type": "application/json"
            }
            self.session.post(LOGOUT_ENDPOINT, headers=headers)
        except Exception as e:
            logger.warning(f"Error during logout: {e}")
        finally:
            # Clear auth state regardless of logout success
            self.auth.access_token = None
            self.auth.refresh_token = None
            self.auth.token_expiry = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.logout()
        self.session.close()


# Example usage
if __name__ == "__main__":
    import os
    from dotenv import load_dotenv
    
    load_dotenv()
    
    auth = BhoonidhiAuth(
        user_id=os.getenv("BH_USER_ID"),
        password=os.getenv("BH_PASSWORD")
    )
    
    with BhoonidhiClient(auth) as client:
        # List available collections
        collections = client.get_collections()
        print(f"Available collections: {[c['id'] for c in collections]}")
        
        # Get details of a specific collection
        if collections:
            collection_id = collections[0]["id"]
            collection = client.get_collection(collection_id)
            print(f"\nCollection {collection_id} details:")
            print(f"Title: {collection.get('title')}")
            print(f"Description: {collection.get('description')}")
            
            # Get items from the collection
            items = client.get_items(collection_id, limit=2)
            print(f"\nFound {len(items)} items in collection {collection_id}")
            for item in items:
                print(f"- {item['id']} ({item['properties'].get('datetime')})")
