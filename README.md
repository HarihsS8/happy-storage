# Happy Storage - Data Lake System

A lightweight, Python-based data lake system for organizing, ingesting, cataloging, and querying data assets. Perfect for small to medium-scale data management scenarios.

## Features

- **Data Ingestion**: Load CSV, JSON, and JSONL files from any source
- **Organized Storage**: Three-tier storage structure (raw → processed → curated)
- **Metadata Cataloging**: Automatic schema detection and asset registration
- **Query Engine**: Filter, aggregate, and select data from the lake
- **Data Validation**: Automatic validation reports for ingested data
- **Export Capabilities**: Export assets to multiple formats
- **Statistics & Monitoring**: Track data lake health and growth

## Architecture

### Core Components

1. **DataLake** (`data_lake.py`)
   - Main orchestrator for all operations
   - Coordinates between storage, ingestion, catalog, and query layers

2. **MetadataCatalog** (`metadata_catalog.py`)
   - Maintains registry of all data assets
   - Tracks schema, lineage, and metadata
   - Persists catalog to JSON for easy versioning

3. **StorageManager** (`storage_manager.py`)
   - Manages three-tier storage zones:
     - **raw**: Original unprocessed data
     - **processed**: Cleaned and transformed data
     - **curated**: Final analysis-ready data
   - Handles file organization and cleanup

4. **DataIngestion** (`data_ingestion.py`)
   - Parses multiple file formats
   - Automatically infers schemas
   - Validates data quality

5. **DataLakeQuery** (`data_lake_query.py`)
   - Provides query interface for accessing data
   - Supports filtering, aggregation, and field selection
   - Works with CSV, JSON, and JSONL formats

## Storage Structure

```
data_lake/
├── storage/
│   ├── raw/
│   │   ├── employees/
│   │   │   └── employees.csv
│   │   └── products/
│   │       └── products.json
│   ├── processed/
│   │   └── cleaned_employees/
│   │       └── employees_clean.csv
│   └── curated/
│       └── employee_analytics/
│           └── employee_summary.json
└── metadata/
    └── catalog.json
```

## Quick Start

### 1. Basic Usage

```python
from data_lake import DataLake

# Initialize the data lake
lake = DataLake()

# Ingest data
result = lake.ingest_data(
    file_path="employees.csv",
    source_name="employees",
    asset_id="emp_raw",
    asset_type="raw",
    file_format="csv"
)

print(f"Ingested {result['records_ingested']} records")
print(f"Schema: {result['schema']}")
```

### 2. Query Data

```python
# Query all data
employees = lake.query_asset("emp_raw")

# Query with filters
high_earners = lake.query_asset(
    "emp_raw",
    filters={"salary": ">80000"}
)

# Select specific fields
names = lake.query_asset(
    "emp_raw",
    fields=["name", "age"]
)
```

### 3. Aggregate Data

```python
# Get statistics
stats = lake.aggregate_asset(
    "emp_raw",
    aggregations={"salary": "avg", "age": "min"}
)

# Group and aggregate
by_department = lake.aggregate_asset(
    "emp_raw",
    group_by="department",
    aggregations={"salary": "sum"}
)
```

### 4. Export Data

```python
# Export to different formats
lake.export_asset("emp_raw", "output/employees.json")
lake.export_asset("emp_raw", "output/employees.csv")
lake.export_asset("emp_raw", "output/employees.jsonl")
```

### 5. View Statistics

```python
# Get overall data lake statistics
stats = lake.get_lake_statistics()
print(f"Total assets: {stats['total_assets']}")
print(f"Total records: {stats['total_records']}")
print(f"Storage used: {stats['storage']['total_size_mb']} MB")
```

## API Reference

### DataLake Class

#### Ingestion
- `ingest_data(file_path, source_name, asset_id, asset_type, file_format)` - Ingest data into the lake

#### Querying
- `query_asset(asset_id, filters, fields)` - Query a data asset
- `aggregate_asset(asset_id, group_by, aggregations)` - Aggregate data
- `filter_data(data, filters)` - Filter records (raw data)
- `select_fields(data, fields)` - Select specific fields

#### Asset Management
- `list_assets(asset_type)` - List all or filtered assets
- `get_asset_info(asset_id)` - Get asset metadata
- `delete_asset(asset_id)` - Remove asset from lake
- `export_asset(asset_id, output_path)` - Export asset

#### Monitoring
- `get_lake_statistics()` - Get lake health metrics

## Supported Data Formats

| Format | Read | Write | Auto-Detection |
|--------|------|-------|-----------------|
| CSV    | ✓    | ✓     | ✓               |
| JSON   | ✓    | ✓     | ✓               |
| JSONL  | ✓    | ✓     | ✓               |

## Schema Detection

The system automatically detects and infers data types:

- `string` - Text data
- `integer` - Whole numbers
- `number` - Floating point numbers
- `boolean` - True/False values
- `datetime` - Date/time values
- `array` - Lists/arrays
- `object` - Nested objects

## Filter Syntax

Filters support comparison operators:

```python
filters = {
    "age": ">30",           # Greater than
    "salary": "<100000",    # Less than
    "status": "!=inactive", # Not equal
    "department": "sales"   # Exact match
}
```

## Aggregation Functions

Supported aggregation types:

- `sum` - Sum of numeric values
- `avg` - Average of numeric values
- `min` - Minimum value
- `max` - Maximum value
- `count` - Count of records

Example:
```python
aggregations = {
    "salary": "sum",
    "age": "avg",
    "hire_date": "count"
}
```

## Validation Report

Each ingested asset includes a validation report:

```python
result = lake.ingest_data(...)
validation = result['validation']

print(f"Valid records: {validation['valid_records']}")
print(f"Invalid records: {validation['invalid_records']}")
for field, stats in validation['field_stats'].items():
    print(f"{field}: {stats['non_null_count']} non-null values")
```

## Example Usage

See [example_usage.py](example_usage.py) for a complete demonstration including:

1. Data ingestion from CSV and JSON
2. Listing and viewing assets
3. Querying with filters
4. Data aggregation and statistics
5. Asset export to multiple formats

Run the example:
```bash
python example_usage.py
```

## Directory Structure

```
happy-storage/
├── data_lake.py              # Main orchestrator class
├── metadata_catalog.py       # Asset cataloging
├── storage_manager.py        # Storage management
├── data_ingestion.py         # Data ingestion layer
├── data_lake_query.py        # Query engine
├── example_usage.py          # Example demonstrations
├── requirements.txt          # Dependencies
└── README.md                 # This file

data_lake/                    # Generated at runtime
├── storage/                  # Actual data files
└── metadata/                 # Catalog metadata
```

## Use Cases

1. **Data Collection Hub**: Centralize data from multiple sources
2. **Data Organization**: Structure and catalog diverse datasets
3. **Simple Analytics**: Run basic queries and aggregations
4. **Data Preparation**: Organize raw data for cleaning and processing
5. **Reporting**: Export data in multiple formats for reporting tools

## Future Enhancements

- SQL-based query interface
- Parquet and ORC file support
- AWS S3 integration
- Data versioning and lineage tracking
- Partitioning and indexing
- Data profiling and quality metrics
- Access control and permissions
- Scheduled ingestion pipelines
- Change data capture (CDC)

## Requirements

- Python 3.7+
- Standard library modules only (no external dependencies)

Optional for advanced features:
- pandas (for advanced analytics)
- pyarrow (for Parquet support)
- boto3 (for AWS S3 integration)

## License

MIT License - Feel free to use and modify for your projects
