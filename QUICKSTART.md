# Quick Start Guide - Happy Storage Data Lake

## Installation & Setup

No external dependencies required! The data lake uses only Python standard library modules.

```bash
# Clone or navigate to the repository
cd happy-storage

# (Optional) Create a virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

## Basic Usage - 5 Minutes

### 1. Create Data and Ingest

```python
from data_lake import DataLake

# Initialize the data lake
lake = DataLake()

# Ingest your data
result = lake.ingest_data(
    file_path="your_data.csv",
    source_name="my_source",
    asset_id="my_first_asset",
    asset_type="raw",
    file_format="csv"
)

print(f"✓ Ingested {result['records_ingested']} records")
```

### 2. Query Your Data

```python
# Get all data
all_data = lake.query_asset("my_first_asset")

# Query with filters
filtered = lake.query_asset(
    "my_first_asset",
    filters={"age": ">25", "status": "active"}
)

# Get specific fields
subset = lake.query_asset(
    "my_first_asset",
    fields=["name", "email"]
)
```

### 3. Aggregate & Analyze

```python
# Simple aggregation
stats = lake.aggregate_asset(
    "my_first_asset",
    aggregations={"salary": "avg", "age": "min"}
)

# Group and aggregate
by_group = lake.aggregate_asset(
    "my_first_asset",
    group_by="department",
    aggregations={"salary": "sum"}
)
```

### 4. Export Results

```python
# Export to different formats
lake.export_asset("my_first_asset", "output/data.json")
lake.export_asset("my_first_asset", "output/data.csv")
lake.export_asset("my_first_asset", "output/data.jsonl")
```

## File Structure

After ingestion, your data is organized like this:

```
data_lake/
├── storage/
│   ├── raw/           # Original data
│   ├── processed/     # Cleaned/transformed data
│   └── curated/       # Analysis-ready data
└── metadata/
    └── catalog.json   # Asset registry
```

## Common Tasks

### List All Assets
```python
assets = lake.list_assets()
for asset in assets:
    print(f"{asset['id']}: {asset['metadata']['record_count']} records")
```

### View Asset Details
```python
info = lake.get_asset_info("my_first_asset")
print(f"Schema: {info['schema']}")
print(f"Location: {info['location']}")
```

### Monitor Storage
```python
stats = lake.get_lake_statistics()
print(f"Total assets: {stats['total_assets']}")
print(f"Total records: {stats['total_records']}")
print(f"Storage used: {stats['storage']['total_size_mb']} MB")
```

### Delete Assets
```python
deleted = lake.delete_asset("my_first_asset")
if deleted:
    print("✓ Asset deleted")
```

## Running Examples

```bash
# Run the full demonstration
python example_usage.py

# Run unit tests
python -m unittest test_data_lake -v
```

## Supported File Formats

- **CSV** (.csv) - Comma-separated values
- **JSON** (.json) - JSON array or single object
- **JSONL** (.jsonl) - JSON Lines (one JSON object per line)

## Data Type Detection

The system automatically detects:
- `string` - Text
- `integer` - Whole numbers
- `number` - Decimal numbers
- `boolean` - True/False
- `datetime` - Dates and timestamps
- `array` - Lists
- `object` - Nested objects

## Query Filters

Use comparison operators in filters:

```python
filters = {
    "age": ">30",              # Greater than
    "salary": "<100000",       # Less than
    "status": "!=pending",     # Not equal
    "name": "Alice"            # Exact match
}
```

## Aggregations

Supported operations:
- `sum` - Total
- `avg` - Average
- `min` - Minimum value
- `max` - Maximum value
- `count` - Record count

## Troubleshooting

**Q: "File not found" error?**
- Check file path is correct and file exists

**Q: Schema detection isn't working?**
- Ensure first row has data (not empty)
- Check data types are consistent

**Q: Exported file is empty?**
- Verify asset exists: `lake.list_assets()`
- Check file permissions

## Next Steps

1. **Process Data**: Move cleaned data from raw → processed zone
2. **Build Transformations**: Create ETL pipelines
3. **Advanced Queries**: Combine filters with field selection
4. **Export & Report**: Generate reports in multiple formats

## API Reference

### Main Methods

```
lake.ingest_data(file_path, source_name, asset_id, asset_type, file_format)
lake.query_asset(asset_id, filters=None, fields=None)
lake.aggregate_asset(asset_id, group_by=None, aggregations=None)
lake.list_assets(asset_type=None)
lake.get_asset_info(asset_id)
lake.delete_asset(asset_id)
lake.export_asset(asset_id, output_path)
lake.get_lake_statistics()
```

For complete documentation, see [README.md](README.md)

Happy data organizing! 🎉
