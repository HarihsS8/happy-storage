import csv
import json
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime


class DataLakeQuery:
    """Query interface for accessing data lake assets."""
    
    def __init__(self, storage_root: str = "data_lake/storage"):
        self.storage_root = Path(storage_root)
    
    def read_csv(self, zone: str, dataset: str, filename: str) -> List[Dict[str, Any]]:
        """Read CSV file from data lake."""
        file_path = self.storage_root / zone / dataset / filename
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        data = []
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            data = list(reader)
        
        return data
    
    def read_json(self, zone: str, dataset: str, filename: str) -> List[Dict[str, Any]]:
        """Read JSON file from data lake."""
        file_path = self.storage_root / zone / dataset / filename
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        with open(file_path, 'r', encoding='utf-8') as f:
            content = json.load(f)
        
        if isinstance(content, list):
            return content
        else:
            return [content]
    
    def read_jsonl(self, zone: str, dataset: str, filename: str) -> List[Dict[str, Any]]:
        """Read JSONL file from data lake."""
        file_path = self.storage_root / zone / dataset / filename
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        data = []
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    data.append(json.loads(line))
        
        return data
    
    def filter_data(
        self,
        data: List[Dict[str, Any]],
        filters: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Filter data based on conditions.
        
        Example filters:
            {"age": ">30", "status": "active"}
        """
        filtered = []
        
        for record in data:
            match = True
            
            for field, condition in filters.items():
                if field not in record:
                    match = False
                    break
                
                value = record[field]
                
                if isinstance(condition, str):
                    if condition.startswith(">"):
                        if not (float(value) > float(condition[1:])):
                            match = False
                    elif condition.startswith("<"):
                        if not (float(value) < float(condition[1:])):
                            match = False
                    elif condition.startswith("!="):
                        if not (str(value) != condition[2:]):
                            match = False
                    else:
                        if str(value) != condition:
                            match = False
                else:
                    if value != condition:
                        match = False
                
                if not match:
                    break
            
            if match:
                filtered.append(record)
        
        return filtered
    
    def select_fields(
        self,
        data: List[Dict[str, Any]],
        fields: List[str]
    ) -> List[Dict[str, Any]]:
        """Select specific fields from data."""
        selected = []
        
        for record in data:
            selected_record = {k: v for k, v in record.items() if k in fields}
            selected.append(selected_record)
        
        return selected
    
    def aggregate(
        self,
        data: List[Dict[str, Any]],
        group_by: Optional[str] = None,
        aggregations: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """
        Aggregate data.
        
        aggregations example: {"amount": "sum", "age": "avg"}
        """
        if not aggregations:
            aggregations = {}
        
        if group_by:
            # Group and aggregate
            groups = {}
            
            for record in data:
                key = record.get(group_by)
                if key not in groups:
                    groups[key] = []
                groups[key].append(record)
            
            result = {}
            for group_key, group_records in groups.items():
                result[group_key] = {}
                
                for agg_field, agg_type in aggregations.items():
                    values = [float(r.get(agg_field, 0)) for r in group_records if r.get(agg_field)]
                    
                    if agg_type == "sum":
                        result[group_key][agg_field] = sum(values)
                    elif agg_type == "avg":
                        result[group_key][agg_field] = sum(values) / len(values) if values else 0
                    elif agg_type == "min":
                        result[group_key][agg_field] = min(values) if values else None
                    elif agg_type == "max":
                        result[group_key][agg_field] = max(values) if values else None
                    elif agg_type == "count":
                        result[group_key][agg_field] = len(group_records)
            
            return result
        else:
            # Simple aggregations
            result = {}
            
            for agg_field, agg_type in aggregations.items():
                values = [float(r.get(agg_field, 0)) for r in data if r.get(agg_field)]
                
                if agg_type == "sum":
                    result[agg_field] = sum(values)
                elif agg_type == "avg":
                    result[agg_field] = sum(values) / len(values) if values else 0
                elif agg_type == "min":
                    result[agg_field] = min(values) if values else None
                elif agg_type == "max":
                    result[agg_field] = max(values) if values else None
                elif agg_type == "count":
                    result[agg_field] = len(data)
            
            return result
