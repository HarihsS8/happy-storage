import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional


class MetadataCatalog:
    """Manages metadata for all data assets in the data lake."""
    
    def __init__(self, metadata_dir: str = "data_lake/metadata"):
        self.metadata_dir = Path(metadata_dir)
        self.metadata_dir.mkdir(parents=True, exist_ok=True)
        self.catalog_file = self.metadata_dir / "catalog.json"
        self.catalog = self._load_catalog()
    
    def _load_catalog(self) -> Dict[str, Any]:
        """Load catalog from disk or create new one."""
        if self.catalog_file.exists():
            with open(self.catalog_file, 'r') as f:
                return json.load(f)
        return {"assets": {}, "created_at": datetime.now().isoformat()}
    
    def _save_catalog(self) -> None:
        """Persist catalog to disk."""
        with open(self.catalog_file, 'w') as f:
            json.dump(self.catalog, f, indent=2)
    
    def register_asset(
        self,
        asset_id: str,
        location: str,
        asset_type: str,
        schema: Optional[Dict] = None,
        metadata: Optional[Dict] = None
    ) -> None:
        """Register a new data asset in the catalog."""
        self.catalog["assets"][asset_id] = {
            "id": asset_id,
            "location": location,
            "type": asset_type,
            "schema": schema or {},
            "metadata": metadata or {},
            "created_at": datetime.now().isoformat(),
            "last_updated": datetime.now().isoformat(),
            "version": 1
        }
        self._save_catalog()
    
    def get_asset(self, asset_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve asset metadata by ID."""
        return self.catalog["assets"].get(asset_id)
    
    def list_assets(self, asset_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """List all assets or filter by type."""
        assets = list(self.catalog["assets"].values())
        if asset_type:
            assets = [a for a in assets if a["type"] == asset_type]
        return assets
    
    def update_asset(self, asset_id: str, **kwargs) -> None:
        """Update asset metadata."""
        if asset_id in self.catalog["assets"]:
            self.catalog["assets"][asset_id].update({
                **kwargs,
                "last_updated": datetime.now().isoformat()
            })
            self._save_catalog()
    
    def delete_asset(self, asset_id: str) -> bool:
        """Remove asset from catalog."""
        if asset_id in self.catalog["assets"]:
            del self.catalog["assets"][asset_id]
            self._save_catalog()
            return True
        return False
