"""
Example usage of the Happy Storage Data Lake system.
"""

import json
from data_lake import DataLake


def create_sample_data():
    """Create sample CSV and JSON files for testing."""
    import csv
    
    # Create sample CSV
    csv_data = [
        {"id": "1", "name": "Alice", "age": "28", "salary": "75000"},
        {"id": "2", "name": "Bob", "age": "35", "salary": "85000"},
        {"id": "3", "name": "Charlie", "age": "42", "salary": "95000"},
        {"id": "4", "name": "Diana", "age": "31", "salary": "80000"},
    ]
    
    with open("sample_employees.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["id", "name", "age", "salary"])
        writer.writeheader()
        writer.writerows(csv_data)
    
    # Create sample JSON
    json_data = [
        {"product_id": "P001", "product_name": "Laptop", "price": 1200, "stock": 50},
        {"product_id": "P002", "product_name": "Monitor", "price": 350, "stock": 120},
        {"product_id": "P003", "product_name": "Keyboard", "price": 80, "stock": 300},
    ]
    
    with open("sample_products.json", "w") as f:
        json.dump(json_data, f, indent=2)
    
    print("✓ Sample data files created")


def main():
    """Demonstrate data lake functionality."""
    
    print("=" * 60)
    print("Happy Storage Data Lake - Example Usage")
    print("=" * 60)
    
    # Initialize data lake
    lake = DataLake()
    
    # Create sample data
    create_sample_data()
    
    print("\n1. INGESTING DATA")
    print("-" * 60)
    
    # Ingest CSV data
    result1 = lake.ingest_data(
        file_path="sample_employees.csv",
        source_name="employees",
        asset_id="emp_raw",
        asset_type="raw",
        file_format="csv"
    )
    print(f"✓ Ingested employees data: {result1['records_ingested']} records")
    print(f"  Schema: {list(result1['schema'].keys())}")
    
    # Ingest JSON data
    result2 = lake.ingest_data(
        file_path="sample_products.json",
        source_name="products",
        asset_id="prod_raw",
        asset_type="raw",
        file_format="json"
    )
    print(f"✓ Ingested products data: {result2['records_ingested']} records")
    print(f"  Schema: {list(result2['schema'].keys())}")
    
    print("\n2. LISTING ASSETS")
    print("-" * 60)
    
    assets = lake.list_assets()
    print(f"Total assets in lake: {len(assets)}")
    for asset in assets:
        print(f"  - {asset['id']} (type: {asset['type']}, records: {asset['metadata'].get('record_count')})")
    
    print("\n3. QUERYING DATA")
    print("-" * 60)
    
    # Query all employees
    employees = lake.query_asset("emp_raw")
    print(f"All employees ({len(employees)} records):")
    for emp in employees:
        print(f"  - {emp['name']}: age {emp['age']}, salary ${emp['salary']}")
    
    # Query with filters
    high_earners = lake.query_asset(
        "emp_raw",
        filters={"salary": ">80000"}
    )
    print(f"\nEmployees with salary > $80,000:")
    for emp in high_earners:
        print(f"  - {emp['name']}: ${emp['salary']}")
    
    # Query with field selection
    names_only = lake.query_asset(
        "emp_raw",
        fields=["name", "age"]
    )
    print(f"\nEmployee names and ages:")
    for emp in names_only:
        print(f"  - {emp['name']}: {emp['age']} years old")
    
    print("\n4. AGGREGATIONS")
    print("-" * 60)
    
    # Simple aggregations
    stats = lake.aggregate_asset(
        "emp_raw",
        aggregations={"age": "avg", "salary": "avg"}
    )
    print(f"Employee statistics:")
    print(f"  - Average age: {stats['age']:.1f}")
    print(f"  - Average salary: ${stats['salary']:,.2f}")
    
    print("\n5. ASSET INFORMATION")
    print("-" * 60)
    
    asset_info = lake.get_asset_info("prod_raw")
    if asset_info:
        print(f"Asset ID: {asset_info['id']}")
        print(f"Type: {asset_info['type']}")
        print(f"Location: {asset_info['location']}")
        print(f"Created: {asset_info['created_at']}")
        print(f"Schema: {asset_info['schema']}")
    
    print("\n6. DATA LAKE STATISTICS")
    print("-" * 60)
    
    stats = lake.get_lake_statistics()
    print(f"Total assets: {stats['total_assets']}")
    print(f"Total records: {stats['total_records']}")
    print(f"Assets by type: {stats['assets_by_type']}")
    print(f"Storage: {stats['storage']['file_count']} files, {stats['storage']['total_size_mb']} MB")
    
    print("\n7. EXPORTING DATA")
    print("-" * 60)
    
    # Export to different formats
    export_json = lake.export_asset("emp_raw", "output/employees.json")
    print(f"✓ Exported to JSON: {export_json}")
    
    export_csv = lake.export_asset("emp_raw", "output/employees.csv")
    print(f"✓ Exported to CSV: {export_csv}")
    
    print("\n" + "=" * 60)
    print("Data Lake Demo Complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
