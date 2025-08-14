#!/usr/bin/env python3
"""
Create Portable Iceberg Database
Creates iceberg.db and warehouse with relative paths
"""

from pathlib import Path
import pyarrow as pa
from pyiceberg.catalog import load_catalog
from pyiceberg.schema import Schema
from pyiceberg.types import (
    NestedField, StringType, IntegerType, DoubleType, TimestampType, BooleanType
)


def create_database(output_dir=".", namespace="demo", table_name="employees"):
    """Create portable Iceberg database with sample data"""

    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)

    warehouse_path = output_path / "warehouse"
    warehouse_path.mkdir(exist_ok=True)

    db_path = output_path / "iceberg.db"

    # KEY: Use load_catalog with configuration
    catalog_config = {
        "type": "sql",
        "uri": f"sqlite:///{db_path}",
        "warehouse": "./warehouse"  # Relative path - this makes it portable
    }

    catalog = load_catalog("catalog", **catalog_config)

    # Create namespace if it doesn't exist
    try:
        catalog.create_namespace(namespace)
        print(f"   Created namespace: {namespace}")
    except Exception as e:
        if "already exists" in str(e):
            print(f"   Namespace '{namespace}' already exists")
        else:
            raise

    # Define table schema
    schema = Schema(
        NestedField(1, "id", IntegerType(), required=True),
        NestedField(2, "name", StringType(), required=True),
        NestedField(3, "age", IntegerType()),
        NestedField(4, "salary", DoubleType()),
        NestedField(5, "active", BooleanType()),
        NestedField(6, "created_at", TimestampType())
    )

    # Create table
    table_identifier = f"{namespace}.{table_name}"
    table = catalog.create_table(table_identifier, schema=schema)

    # Create sample data with correct types
    data = pa.table({
        'id': pa.array([1, 2, 3, 4, 5], type=pa.int32()),
        'name': pa.array(['Alice', 'Bob', 'Charlie', 'Diana', 'Eve'], type=pa.string()),
        'age': pa.array([25, 30, 35, 28, 32], type=pa.int32()),
        'salary': pa.array([50000.0, 60000.0, 75000.0, 55000.0, 68000.0], type=pa.float64()),
        'active': pa.array([True, True, False, True, True], type=pa.bool_()),
        'created_at': pa.array([
            pa.scalar('2024-01-01T00:00:00').cast(pa.timestamp('us')),
            pa.scalar('2024-01-02T00:00:00').cast(pa.timestamp('us')),
            pa.scalar('2024-01-03T00:00:00').cast(pa.timestamp('us')),
            pa.scalar('2024-01-04T00:00:00').cast(pa.timestamp('us')),
            pa.scalar('2024-01-05T00:00:00').cast(pa.timestamp('us'))
        ], type=pa.timestamp('us'))
    })

    # Insert data
    table.append(data)

    print(f"✅ Created portable Iceberg database:")
    print(f"   Database: {db_path}")
    print(f"   Warehouse: {warehouse_path}")
    print(f"   Table: {table_identifier}")
    print(f"   Records: {len(data)}")

    return db_path, warehouse_path


def create_empty_database(output_dir=".", namespace="demo"):
    """Create empty portable Iceberg database without tables"""

    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)

    warehouse_path = output_path / "warehouse"
    warehouse_path.mkdir(exist_ok=True)

    db_path = output_path / "iceberg.db"

    catalog_config = {
        "type": "sql",
        "uri": f"sqlite:///{db_path}",
        "warehouse": "./warehouse"
    }

    catalog = load_catalog("catalog", **catalog_config)

    try:
        catalog.create_namespace(namespace)
        print(f"   Created namespace: {namespace}")
    except Exception as e:
        if "already exists" in str(e):
            print(f"   Namespace '{namespace}' already exists")
        else:
            raise

    print(f"✅ Created empty portable Iceberg database:")
    print(f"   Database: {db_path}")
    print(f"   Warehouse: {warehouse_path}")
    print(f"   Namespace: {namespace}")

    return db_path, warehouse_path


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        output_dir = sys.argv[1]
    else:
        output_dir = input("Output directory (or Enter for current): ").strip() or "."

    create_type = input("Create with sample data? (y/n): ").strip().lower()

    if create_type in ['y', 'yes']:
        namespace = input("Namespace (or Enter for 'demo'): ").strip() or "demo"
        table_name = input("Table name (or Enter for 'employees'): ").strip() or "employees"
        create_database(output_dir, namespace, table_name)
    else:
        namespace = input("Namespace (or Enter for 'demo'): ").strip() or "demo"
        create_empty_database(output_dir, namespace)