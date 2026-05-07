from typing import Dict, Any, List, Optional
from pathlib import Path
from datetime import datetime
import json

from metadata_catalog import MetadataCatalog
from storage_manager import StorageManager
from data_ingestion import DataIngestion
from data_lake_query import DataLakeQuery


class DataLake:
    """Main orchestrator for the data lake system."""
    
    def __init__(
        self,
        storage_root: str = "data_lake/storage",
        metadata_dir: str = "data_lake/metadata"
    ):
        self.storage_manager = StorageManager(storage_root=storage_root)
        self.metadata_catalog = MetadataCatalog(metadata_dir=metadata_dir)
        self.query_engine = DataLakeQuery(storage_root=storage_root)
        self.ingestion = DataIngestion()
    
    def ingest_data(
        self,
        file_path: str,
        source_name: str,
        asset_id: str,
        asset_type: str = "raw",
        file_format: str = "csv"
    ) -> Dict[str, Any]:
        """
        Ingest data into the data lake.
        
        Args:
            file_path: Path to source file
            source_name: Name of data source
            asset_id: Unique identifier for asset
            asset_type: One of 'raw', 'processed', 'curated'
            file_format: One of 'csv', 'json', 'jsonl'
        """
        # Parse data based on format
        if file_format.lower() == "csv":
            data, schema = self.ingestion.ingest_csv(file_path)
        elif file_format.lower() == "json":
            data, schema = self.ingestion.ingest_json(file_path)
        elif file_format.lower() == "jsonl":
            data, schema = self.ingestion.ingest_jsonl(file_path)
        else:
            raise ValueError(f"Unsupported format: {file_format}")
        
        # Validate data
        validation_report = self.ingestion.validate_data(data, schema)
        
        # Store based on asset type
        if asset_type == "raw":
            stored_path = self.storage_manager.store_raw_data(source_name, file_path)
        elif asset_type == "processed":
            stored_path = self.storage_manager.store_processed_data(source_name, file_path)
        elif asset_type == "curated":
            stored_path = self.storage_manager.store_curated_data(source_name, file_path)
        else:
            raise ValueError(f"Unsupported asset type: {asset_type}")
        
        # Register in metadata catalog
        self.metadata_catalog.register_asset(
            asset_id=asset_id,
            location=stored_path,
            asset_type=asset_type,
            schema=schema,
            metadata={
                "source": source_name,
                "format": file_format,
                "record_count": len(data),
                "validation_report": validation_report
            }
        )
        
        return {
            "asset_id": asset_id,
            "location": stored_path,
            "records_ingested": len(data),
            "schema": schema,
            "validation": validation_report
        }
    
    def list_assets(
        self,
        asset_type: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """List all assets in the data lake."""
        return self.metadata_catalog.list_assets(asset_type=asset_type)
    
    def get_asset_info(self, asset_id: str) -> Optional[Dict[str, Any]]:
        """Get detailed information about an asset."""
        return self.metadata_catalog.get_asset(asset_id)
    
    def query_asset(
        self,
        asset_id: str,
        filters: Optional[Dict[str, Any]] = None,
        fields: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """Query an asset from the data lake."""
        asset = self.metadata_catalog.get_asset(asset_id)
        if not asset:
            raise ValueError(f"Asset not found: {asset_id}")
        
        # Parse location to get zone, dataset, filename
        location = asset["location"]
        parts = Path(location).parts
        
        # Expected format: data_lake/storage/zone/dataset/filename
        if len(parts) < 4:
            raise ValueError(f"Invalid asset location format: {location}")
        
        zone = parts[-3]
        dataset = parts[-2]
        filename = parts[-1]
        
        # Read asset based on format
        file_format = asset["metadata"].get("format", "csv").lower()
        
        if file_format == "csv":
            data = self.query_engine.read_csv(zone, dataset, filename)
        elif file_format == "json":
            data = self.query_engine.read_json(zone, dataset, filename)
        elif file_format == "jsonl":
            data = self.query_engine.read_jsonl(zone, dataset, filename)
        else:
            raise ValueError(f"Unsupported format: {file_format}")
        
        # Apply filters
        if filters:
            data = self.query_engine.filter_data(data, filters)
        
        # Select fields
        if fields:
            data = self.query_engine.select_fields(data, fields)
        
        return data
    
    def aggregate_asset(
        self,
        asset_id: str,
        group_by: Optional[str] = None,
        aggregations: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """Aggregate data from an asset."""
        data = self.query_asset(asset_id)
        return self.query_engine.aggregate(data, group_by=group_by, aggregations=aggregations)
    
    def delete_asset(self, asset_id: str) -> bool:
        """Delete an asset from the data lake."""
        asset = self.metadata_catalog.get_asset(asset_id)
        if not asset:
            return False
        
        location = asset["location"]
        parts = Path(location).parts
        
        if len(parts) >= 4:
            zone = parts[-3]
            relative_path = "/".join(parts[-2:])
            self.storage_manager.delete_asset(zone, relative_path)
        
        self.metadata_catalog.delete_asset(asset_id)
        return True
    
    def get_lake_statistics(self) -> Dict[str, Any]:
        """Get overall statistics about the data lake."""
        storage_info = self.storage_manager.get_storage_info()
        assets = self.metadata_catalog.list_assets()
        
        assets_by_type = {}
        total_records = 0
        
        for asset in assets:
            asset_type = asset["type"]
            if asset_type not in assets_by_type:
                assets_by_type[asset_type] = 0
            assets_by_type[asset_type] += 1
            
            total_records += asset["metadata"].get("record_count", 0)
        
        return {
            "total_assets": len(assets),
            "assets_by_type": assets_by_type,
            "total_records": total_records,
            "storage": storage_info
        }
    
    def export_asset(self, asset_id: str, output_path: str) -> str:
        """Export an asset to a file."""
        asset = self.metadata_catalog.get_asset(asset_id)
        if not asset:
            raise ValueError(f"Asset not found: {asset_id}")
        
        data = self.query_asset(asset_id)
        
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        if output_path.suffix.lower() == ".json":
            with open(output_path, 'w') as f:
                json.dump(data, f, indent=2)
        elif output_path.suffix.lower() == ".jsonl":
            with open(output_path, 'w') as f:
                for record in data:
                    f.write(json.dumps(record) + "\n")
        elif output_path.suffix.lower() == ".csv":
            import csv
            if data:
                with open(output_path, 'w', newline='') as f:
                    writer = csv.DictWriter(f, fieldnames=data[0].keys())
                    writer.writeheader()
                    writer.writerows(data)
        else:
            raise ValueError(f"Unsupported export format: {output_path.suffix}")
        
        return str(output_path)
