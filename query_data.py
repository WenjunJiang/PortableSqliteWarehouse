#!/usr/bin/env python3
"""
Test Portable Iceberg Database
Simple script to verify iceberg.db and warehouse are portable
"""

import os
from pathlib import Path
from pyiceberg.catalog import load_catalog


def test_portable_database(db_path="./iceberg.db"):
    """Test if the portable database works"""

    print(f"Testing portable Iceberg database...")
    print(f"Database: {db_path}")
    print(f"Current directory: {os.getcwd()}")

    # Check if files exist
    if not Path(db_path).exists():
        print(f"❌ Database file not found: {db_path}")
        return False

    warehouse_path = Path(db_path).parent / "warehouse"
    if not warehouse_path.exists():
        print(f"❌ Warehouse directory not found: {warehouse_path}")
        return False

    print(f"✅ Files found")
    print(f"   Database: {Path(db_path).absolute()}")
    print(f"   Warehouse: {warehouse_path.absolute()}")

    try:
        # Load catalog with relative warehouse path
        catalog_config = {
            "type": "sql",
            "uri": f"sqlite:///{db_path}",
            "warehouse": "./warehouse"  # Relative path
        }

        catalog = load_catalog("test_catalog", **catalog_config)
        print(f"✅ Catalog loaded successfully")

        # List tables
        tables = []
        for ns in catalog.list_namespaces():
            for table_id in catalog.list_tables(ns):
                tables.append(table_id)
                print(f"✅ Found table: {table_id}")

        if not tables:
            print(f"⚠️  No tables found")
            return True

        # Try to read data from first table
        table = catalog.load_table(tables[0])
        data = table.scan().limit(1).to_arrow()

        print(f"✅ Successfully read data from {tables[0]}")
        print(f"   Row count: {len(data)}")

        if len(data) > 0:
            df = data.to_pandas()
            print(f"   Columns: {list(df.columns)}")
            print(f"   Sample data: {df.iloc[0].to_dict()}")

        print(f"\n🎉 Portable database test PASSED!")
        return True

    except Exception as e:
        print(f"❌ Test FAILED: {e}")
        return False


if __name__ == "__main__":
    import sys

    db_path = sys.argv[1] if len(sys.argv) > 1 else "./tmp/iceberg.db"
    test_portable_database(db_path)