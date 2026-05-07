import csv
import json
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime


class DataIngestion:
    """Handles data ingestion from various sources."""
    
    @staticmethod
    def ingest_csv(file_path: str) -> tuple[List[Dict[str, Any]], Dict[str, Any]]:
        """
        Ingest CSV file and extract schema.
        Returns (data, schema)
        """
        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        data = []
        schema = {}
        
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            headers = reader.fieldnames or []
            
            for row in reader:
                data.append(row)
            
            # Infer schema from first row
            if data:
                for header in headers:
                    sample_value = data[0].get(header, "")
                    schema[header] = DataIngestion._infer_type(sample_value)
        
        return data, schema
    
    @staticmethod
    def ingest_json(file_path: str) -> tuple[List[Dict[str, Any]], Dict[str, Any]]:
        """Ingest JSON file."""
        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        with open(file_path, 'r', encoding='utf-8') as f:
            content = json.load(f)
        
        # Handle both list of objects and single object
        if isinstance(content, list):
            data = content
        else:
            data = [content]
        
        # Infer schema
        schema = {}
        if data:
            for key in data[0].keys():
                sample_value = data[0][key]
                schema[key] = DataIngestion._infer_type(sample_value)
        
        return data, schema
    
    @staticmethod
    def ingest_jsonl(file_path: str) -> tuple[List[Dict[str, Any]], Dict[str, Any]]:
        """Ingest JSON Lines file (one JSON object per line)."""
        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        data = []
        schema = {}
        
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    data.append(json.loads(line))
        
        # Infer schema from first record
        if data:
            for key in data[0].keys():
                sample_value = data[0][key]
                schema[key] = DataIngestion._infer_type(sample_value)
        
        return data, schema
    
    @staticmethod
    def _infer_type(value: Any) -> str:
        """Infer data type from value."""
        if isinstance(value, bool):
            return "boolean"
        elif isinstance(value, int):
            return "integer"
        elif isinstance(value, float):
            return "number"
        elif isinstance(value, str):
            # Try to detect date/datetime
            if DataIngestion._is_datetime(value):
                return "datetime"
            return "string"
        elif isinstance(value, list):
            return "array"
        elif isinstance(value, dict):
            return "object"
        else:
            return "unknown"
    
    @staticmethod
    def _is_datetime(value: str) -> bool:
        """Check if string looks like a datetime."""
        datetime_formats = [
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%d",
            "%Y-%m-%dT%H:%M:%S",
        ]
        
        for fmt in datetime_formats:
            try:
                datetime.strptime(value, fmt)
                return True
            except ValueError:
                continue
        
        return False
    
    @staticmethod
    def validate_data(data: List[Dict], schema: Dict[str, str]) -> Dict[str, Any]:
        """Validate data against schema."""
        validation_report = {
            "total_records": len(data),
            "valid_records": 0,
            "invalid_records": 0,
            "field_stats": {},
            "errors": []
        }
        
        for field in schema:
            validation_report["field_stats"][field] = {
                "type": schema[field],
                "non_null_count": 0,
                "null_count": 0
            }
        
        for idx, record in enumerate(data):
            record_valid = True
            
            for field, expected_type in schema.items():
                value = record.get(field)
                
                if value is None or value == "":
                    validation_report["field_stats"][field]["null_count"] += 1
                else:
                    validation_report["field_stats"][field]["non_null_count"] += 1
            
            if record_valid:
                validation_report["valid_records"] += 1
            else:
                validation_report["invalid_records"] += 1
        
        return validation_report
