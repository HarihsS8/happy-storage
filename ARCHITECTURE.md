# Architecture & Design

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Data Lake User Interface                │
│                      (DataLake class)                        │
└──────────────────────────┬──────────────────────────────────┘
               ┌───────────┴────────────┐
               │                        │
    ┌──────────▼──────────┐  ┌─────────▼──────────┐
    │  Query Interface    │  │ Asset Management   │
    │  - filter_data()    │  │ - register_asset() │
    │  - select_fields()  │  │ - list_assets()    │
    │  - aggregate()      │  │ - delete_asset()   │
    └──────────┬──────────┘  └─────────┬──────────┘
               │                        │
    ┌──────────▼──────────┐  ┌─────────▼──────────┐
    │  Data Lake Query    │  │ Metadata Catalog   │
    │  - read_csv()       │  │ - catalog.json     │
    │  - read_json()      │  │ - Schema tracking  │
    │  - read_jsonl()     │  │ - Asset lineage    │
    └──────────┬──────────┘  └─────────┬──────────┘
               │                        │
               └───────────┬────────────┘
                           │
            ┌──────────────▼──────────────┐
            │   Storage Manager           │
            │  - Three-tier organization  │
            │  - File operations          │
            │  - Storage statistics       │
            └──────────────┬──────────────┘
                           │
        ┌──────────────────┼──────────────────┐
        │                  │                  │
     ┌──▼──┐          ┌───▼────┐        ┌───▼────┐
     │ Raw │          │Processed│       │Curated │
     │Zone │          │ Zone    │       │ Zone   │
     └─────┘          └─────────┘       └────────┘
```

## Core Components

### 1. DataLake (Orchestrator)
**Responsibility**: Coordinate all subsystems
- High-level API for users
- Routes commands to appropriate components
- Manages workflow

### 2. DataIngestion
**Responsibility**: Parse and validate incoming data
- Supports CSV, JSON, JSONL formats
- Automatic schema inference
- Data validation reporting

### 3. StorageManager
**Responsibility**: Organize and manage files
- Three-tier storage zones (raw → processed → curated)
- File organization by source/dataset
- Storage statistics and cleanup

### 4. MetadataCatalog
**Responsibility**: Track all data assets
- Maintains central registry in `catalog.json`
- Tracks schema, lineage, and metadata
- Version tracking

### 5. DataLakeQuery
**Responsibility**: Query and transform data
- Filter records based on conditions
- Select specific fields
- Aggregate/group data

## Design Decisions

### 1. **File-Based Storage Over Database**
**Why**: Simplicity, no external dependencies, flexibility
- Easy to understand and debug
- Version control friendly
- Can add database later

### 2. **Three-Tier Zone Architecture**
**Why**: Separation of concerns, data governance
- **Raw**: Immutable source data
- **Processed**: Cleaned and transformed
- **Curated**: Analysis-ready datasets
- Clear data lineage

### 3. **JSON Metadata Catalog**
**Why**: Human-readable, version-controllable, extensible
- Single source of truth
- Easy to inspect and modify
- Natural integration with Python

### 4. **Zero External Dependencies**
**Why**: Accessibility and portability
- Pure Python standard library
- Works out of box
- Easy to extend with optional dependencies

### 5. **Schema Inference**
**Why**: Reduce manual configuration
- Automatic type detection
- Reduces data governance burden
- Helps with validation

## Data Flow

```
1. INPUT DATA
   ↓
2. DataIngestion.ingest_*()
   - Parse file format
   - Infer schema
   - Validate data
   ↓
3. StorageManager.store_*()
   - Organize into zones
   - Create directory structure
   ↓
4. MetadataCatalog.register_asset()
   - Record in catalog.json
   - Track metadata
   ↓
5. ASSET REGISTERED
   ↓
6. DataLakeQuery.read_*() / filter() / aggregate()
   - Access data
   - Transform as needed
   ↓
7. OUTPUT
   - Display results
   - Export to file
   - Feed to analysis
```

## Metadata Structure

Each registered asset contains:

```json
{
  "id": "unique_asset_id",
  "location": "path/to/stored/file",
  "type": "raw|processed|curated",
  "schema": {
    "field_name": "data_type",
    "field_name2": "data_type"
  },
  "metadata": {
    "source": "source_name",
    "format": "csv|json|jsonl",
    "record_count": 1000,
    "validation_report": {...}
  },
  "created_at": "2026-05-07T...",
  "last_updated": "2026-05-07T...",
  "version": 1
}
```

## Query Execution Flow

```
lake.query_asset("asset_id", filters={...}, fields=[...])
    ↓
1. MetadataCatalog.get_asset()
   └→ Retrieve asset metadata
    ↓
2. Parse asset location
   └→ Extract zone, dataset, filename
    ↓
3. DataLakeQuery.read_*()
   └→ Load data based on format
    ↓
4. DataLakeQuery.filter_data()
   └→ Apply where conditions (if provided)
    ↓
5. DataLakeQuery.select_fields()
   └→ Choose fields (if provided)
    ↓
6. Return results
    ↓
FILTERED, PROJECTED DATA
```

## Extensibility Points

### Add New File Format
```python
# In DataIngestion
@staticmethod
def ingest_parquet(file_path: str):
    # Parse Parquet
    # Infer schema
    # Return (data, schema)
    pass
```

### Add Cloud Storage
```python
# In StorageManager
def store_to_s3(self, zone: str, key: str, file_path: str):
    # Use boto3 to upload
    pass
```

### Add Advanced Queries
```python
# In DataLakeQuery
def join_data(self, asset1, asset2, on_field):
    # Join datasets
    pass

def full_text_search(self, asset_id, query):
    # Search across fields
    pass
```

## Performance Considerations

### Current Limitations
- All data loaded into memory for queries
- No indexing or partitioning
- Sequential file scans

### Future Optimizations
- Lazy loading with chunking
- Parquet/columnar format support
- Partitioned storage
- SQL query engine integration
- Distributed processing (Spark)

## Security Considerations

### Current Implementation
- No access control
- No encryption
- Single-user model

### Future Enhancements
- User authentication
- Role-based access control (RBAC)
- Encryption at rest
- Audit logging
- Data masking for sensitive fields

## Testing Strategy

### Test Coverage
1. **Unit Tests** - Component-level verification
2. **Integration Tests** - End-to-end workflows
3. **Manual Tests** - Example usage demonstration

### Key Test Areas
- Data ingestion from all formats
- Schema inference accuracy
- Filtering and aggregation correctness
- Storage organization
- Metadata catalog persistence
- Export functionality

## Configuration Management

The system can be extended with `config.py`:
- Storage zone definitions
- Ingest validation rules
- Query chunk sizes
- Performance tuning parameters

## Deployment Scenarios

### 1. Local Development
- Single machine file storage
- Personal data projects

### 2. Team Collaboration
- Shared network storage
- Version control integration
- Git-based metadata

### 3. Enterprise
- Cloud storage (S3, GCS, Azure)
- Distributed processing
- Advanced governance

The modular design allows progression from one scenario to the next.
