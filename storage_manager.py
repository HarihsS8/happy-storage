import shutil
from pathlib import Path
from typing import Optional, Dict, Any
import json


class StorageManager:
    """Manages data storage organization in the data lake."""
    
    def __init__(self, storage_root: str = "data_lake/storage"):
        self.storage_root = Path(storage_root)
        self.storage_root.mkdir(parents=True, exist_ok=True)
    
    def _get_zone_path(self, zone: str) -> Path:
        """Get or create a zone (raw, processed, curated)."""
        zone_path = self.storage_root / zone
        zone_path.mkdir(parents=True, exist_ok=True)
        return zone_path
    
    def store_raw_data(self, source_name: str, file_path: str) -> str:
        """
        Store raw data in the raw zone.
        Returns the path where data was stored.
        """
        raw_zone = self._get_zone_path("raw")
        source_dir = raw_zone / source_name
        source_dir.mkdir(parents=True, exist_ok=True)
        
        source_file = Path(file_path)
        if not source_file.exists():
            raise FileNotFoundError(f"Source file not found: {file_path}")
        
        dest_file = source_dir / source_file.name
        shutil.copy2(source_file, dest_file)
        return str(dest_file)
    
    def store_processed_data(self, dataset_name: str, file_path: str) -> str:
        """Store processed/transformed data in the processed zone."""
        processed_zone = self._get_zone_path("processed")
        dataset_dir = processed_zone / dataset_name
        dataset_dir.mkdir(parents=True, exist_ok=True)
        
        source_file = Path(file_path)
        if not source_file.exists():
            raise FileNotFoundError(f"Source file not found: {file_path}")
        
        dest_file = dataset_dir / source_file.name
        shutil.copy2(source_file, dest_file)
        return str(dest_file)
    
    def store_curated_data(self, table_name: str, file_path: str) -> str:
        """Store curated/refined data in the curated zone."""
        curated_zone = self._get_zone_path("curated")
        table_dir = curated_zone / table_name
        table_dir.mkdir(parents=True, exist_ok=True)
        
        source_file = Path(file_path)
        if not source_file.exists():
            raise FileNotFoundError(f"Source file not found: {file_path}")
        
        dest_file = table_dir / source_file.name
        shutil.copy2(source_file, dest_file)
        return str(dest_file)
    
    def get_zone_contents(self, zone: str) -> Dict[str, list]:
        """List all contents in a zone."""
        zone_path = self._get_zone_path(zone)
        contents = {}
        
        for category_dir in zone_path.iterdir():
            if category_dir.is_dir():
                contents[category_dir.name] = [
                    f.name for f in category_dir.iterdir() if f.is_file()
                ]
        
        return contents
    
    def delete_asset(self, zone: str, asset_path: str) -> bool:
        """Delete an asset from the data lake."""
        full_path = self.storage_root / zone / asset_path
        if full_path.exists():
            if full_path.is_file():
                full_path.unlink()
            elif full_path.is_dir():
                shutil.rmtree(full_path)
            return True
        return False
    
    def get_storage_info(self) -> Dict[str, Any]:
        """Get storage statistics."""
        total_size = 0
        file_count = 0
        
        for file_path in self.storage_root.rglob('*'):
            if file_path.is_file():
                total_size += file_path.stat().st_size
                file_count += 1
        
        return {
            "total_size_mb": round(total_size / (1024 * 1024), 2),
            "file_count": file_count,
            "root": str(self.storage_root)
        }
