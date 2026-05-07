"""
Unit tests for the data lake system.
"""

import unittest
import json
import csv
import tempfile
import os
from pathlib import Path

from data_lake import DataLake
from metadata_catalog import MetadataCatalog
from storage_manager import StorageManager
from data_ingestion import DataIngestion
from data_lake_query import DataLakeQuery


class TestDataIngestion(unittest.TestCase):
    """Test data ingestion functionality."""
    
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.ingestion = DataIngestion()
    
    def tearDown(self):
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def test_ingest_csv(self):
        """Test CSV ingestion."""
        csv_file = Path(self.temp_dir) / "test.csv"
        
        # Create test CSV
        with open(csv_file, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=['id', 'name', 'age'])
            writer.writeheader()
            writer.writerows([
                {'id': '1', 'name': 'Alice', 'age': '30'},
                {'id': '2', 'name': 'Bob', 'age': '25'}
            ])
        
        data, schema = self.ingestion.ingest_csv(str(csv_file))
        
        self.assertEqual(len(data), 2)
        self.assertIn('id', schema)
        self.assertIn('name', schema)
        self.assertEqual(data[0]['name'], 'Alice')
    
    def test_ingest_json(self):
        """Test JSON ingestion."""
        json_file = Path(self.temp_dir) / "test.json"
        
        test_data = [
            {'id': 1, 'value': 100},
            {'id': 2, 'value': 200}
        ]
        
        with open(json_file, 'w') as f:
            json.dump(test_data, f)
        
        data, schema = self.ingestion.ingest_json(str(json_file))
        
        self.assertEqual(len(data), 2)
        self.assertEqual(data[0]['id'], 1)
    
    def test_ingest_jsonl(self):
        """Test JSONL ingestion."""
        jsonl_file = Path(self.temp_dir) / "test.jsonl"
        
        with open(jsonl_file, 'w') as f:
            f.write('{"id": 1, "value": "a"}\n')
            f.write('{"id": 2, "value": "b"}\n')
        
        data, schema = self.ingestion.ingest_jsonl(str(jsonl_file))
        
        self.assertEqual(len(data), 2)
        self.assertEqual(data[1]['value'], 'b')
    
    def test_type_inference(self):
        """Test automatic type inference."""
        types = [
            ("hello", "string"),
            ("123", "string"),
            (123, "integer"),
            (45.67, "number"),
            (True, "boolean"),
            ([1, 2, 3], "array"),
        ]
        
        for value, expected_type in types:
            inferred = self.ingestion._infer_type(value)
            self.assertEqual(inferred, expected_type)
    
    def test_validate_data(self):
        """Test data validation."""
        data = [
            {'name': 'Alice', 'age': '30'},
            {'name': 'Bob', 'age': None},
            {'name': 'Charlie', 'age': '35'}
        ]
        
        schema = {'name': 'string', 'age': 'integer'}
        report = self.ingestion.validate_data(data, schema)
        
        self.assertEqual(report['total_records'], 3)
        self.assertEqual(report['field_stats']['age']['null_count'], 1)


class TestStorageManager(unittest.TestCase):
    """Test storage management functionality."""
    
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.storage_manager = StorageManager(storage_root=self.temp_dir)
        
        # Create a test file
        self.test_file = Path(self.temp_dir) / "test_source.csv"
        self.test_file.write_text("id,name\n1,test")
    
    def tearDown(self):
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def test_store_raw_data(self):
        """Test storing raw data."""
        stored_path = self.storage_manager.store_raw_data("test_source", str(self.test_file))
        
        self.assertIn("raw", stored_path)
        self.assertTrue(Path(stored_path).exists())
    
    def test_storage_info(self):
        """Test storage information."""
        self.storage_manager.store_raw_data("test_source", str(self.test_file))
        
        info = self.storage_manager.get_storage_info()
        
        self.assertGreater(info['file_count'], 0)
        self.assertGreaterEqual(info['total_size_mb'], 0)


class TestMetadataCatalog(unittest.TestCase):
    """Test metadata catalog functionality."""
    
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.catalog = MetadataCatalog(metadata_dir=self.temp_dir)
    
    def tearDown(self):
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def test_register_asset(self):
        """Test asset registration."""
        self.catalog.register_asset(
            asset_id="test_asset",
            location="/path/to/file.csv",
            asset_type="raw",
            schema={"id": "integer", "name": "string"}
        )
        
        asset = self.catalog.get_asset("test_asset")
        
        self.assertIsNotNone(asset)
        self.assertEqual(asset['id'], "test_asset")
        self.assertEqual(asset['type'], "raw")
    
    def test_list_assets(self):
        """Test listing assets."""
        self.catalog.register_asset(
            asset_id="asset1",
            location="/path1",
            asset_type="raw"
        )
        self.catalog.register_asset(
            asset_id="asset2",
            location="/path2",
            asset_type="processed"
        )
        
        all_assets = self.catalog.list_assets()
        raw_assets = self.catalog.list_assets(asset_type="raw")
        
        self.assertEqual(len(all_assets), 2)
        self.assertEqual(len(raw_assets), 1)
    
    def test_delete_asset(self):
        """Test asset deletion."""
        self.catalog.register_asset(
            asset_id="to_delete",
            location="/path/to/file",
            asset_type="raw"
        )
        
        deleted = self.catalog.delete_asset("to_delete")
        asset = self.catalog.get_asset("to_delete")
        
        self.assertTrue(deleted)
        self.assertIsNone(asset)


class TestDataLakeQuery(unittest.TestCase):
    """Test query engine functionality."""
    
    def setUp(self):
        self.query = DataLakeQuery()
    
    def test_filter_data(self):
        """Test data filtering."""
        data = [
            {"name": "Alice", "age": "30", "salary": "60000"},
            {"name": "Bob", "age": "35", "salary": "85000"},
            {"name": "Charlie", "age": "28", "salary": "55000"}
        ]
        
        filtered = self.query.filter_data(data, {"age": ">30"})
        
        self.assertEqual(len(filtered), 1)
        self.assertEqual(filtered[0]['name'], "Bob")
    
    def test_select_fields(self):
        """Test field selection."""
        data = [
            {"id": "1", "name": "Alice", "age": "30"},
            {"id": "2", "name": "Bob", "age": "35"}
        ]
        
        selected = self.query.select_fields(data, ["name", "age"])
        
        self.assertNotIn("id", selected[0])
        self.assertIn("name", selected[0])
    
    def test_aggregate_data(self):
        """Test data aggregation."""
        data = [
            {"amount": "100"},
            {"amount": "200"},
            {"amount": "300"}
        ]
        
        result = self.query.aggregate(
            data,
            aggregations={"amount": "sum"}
        )
        
        self.assertEqual(result['amount'], 600)


class TestIntegration(unittest.TestCase):
    """Integration tests for the complete data lake."""
    
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.lake = DataLake(
            storage_root=f"{self.temp_dir}/storage",
            metadata_dir=f"{self.temp_dir}/metadata"
        )
        
        # Create test CSV file
        self.test_csv = Path(self.temp_dir) / "test_data.csv"
        with open(self.test_csv, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=['id', 'name', 'value'])
            writer.writeheader()
            writer.writerows([
                {'id': '1', 'name': 'Item1', 'value': '100'},
                {'id': '2', 'name': 'Item2', 'value': '200'},
                {'id': '3', 'name': 'Item3', 'value': '150'}
            ])
    
    def tearDown(self):
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def test_end_to_end_workflow(self):
        """Test complete data lake workflow."""
        # Ingest
        result = self.lake.ingest_data(
            file_path=str(self.test_csv),
            source_name="test",
            asset_id="test_asset",
            asset_type="raw",
            file_format="csv"
        )
        
        self.assertEqual(result['records_ingested'], 3)
        
        # Query
        data = self.lake.query_asset("test_asset")
        self.assertEqual(len(data), 3)
        
        # Filter
        filtered = self.lake.query_asset("test_asset", filters={"value": ">100"})
        self.assertEqual(len(filtered), 2)
        
        # Aggregate
        stats = self.lake.aggregate_asset(
            "test_asset",
            aggregations={"value": "sum"}
        )
        self.assertEqual(stats['value'], 450)


if __name__ == '__main__':
    unittest.main()
