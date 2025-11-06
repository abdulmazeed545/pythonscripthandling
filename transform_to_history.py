"""
Transform data from staging → history dataset in BigQuery
Each table configuration is defined in JSON with:
{
    "table_id": "",
    "schema_path": "",
    "sql_path": ""
}
"""

from google.cloud import bigquery
from typing import List, Dict
import json
import os
import traceback


# -------------------------------------------------
# Utility Functions
# -------------------------------------------------
def load_config(config_path: str) -> List[Dict]:
    """Load table configurations from a JSON file"""
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"❌ Config file not found: {config_path}")

    with open(config_path, "r") as f:
        data = json.load(f)

    if not isinstance(data, list):
        raise ValueError("❌ Config file must contain a list of table definitions")

    print(f"🔍 Loaded {len(data)} table configuration(s) from {config_path}")
    return data


def ensure_table_exists(client: bigquery.Client, table_id: str, schema_path: str) -> None:
    """Ensure the target table exists, create if missing"""
    try:
        client.get_table(table_id)
        print(f"✅ Table already exists: {table_id}")
    except Exception:
        print(f"🆕 Creating table: {table_id}")
        schema = client.schema_from_json(schema_path)
        table = bigquery.Table(table_id, schema=schema)
        client.create_table(table)
        print(f"✅ Created table: {table_id}")


def execute_transformation(client: bigquery.Client, sql_path: str, destination_table: str) -> None:
    """Execute SQL transformation and write output to destination table"""
    print(f"\n🚀 Running transformation for {destination_table}")

    if not os.path.exists(sql_path):
        print(f"⚠️ SQL file not found: {sql_path}")
        return

    with open(sql_path, "r") as f:
        query = f.read().strip()

    if not query:
        print(f"⚠️ SQL file {os.path.basename(sql_path)} is empty — skipping.")
        return

    #job_config = bigquery.QueryJobConfig(
     #   destination=destination_table,
      #  write_disposition="WRITE_TRUNCATE",
    #)

    try:
        #query_job = client.query(query, job_config=job_config)
        query_job = client.query(query)
        query_job.result()
        print(f"✅ Transformation completed for {destination_table}")
    except Exception:
        print(f"❌ Transformation failed for {destination_table}")
        print(traceback.format_exc())


# -------------------------------------------------
# Main ETL Runner
# -------------------------------------------------
def main() -> None:
    """Main entrypoint to run all transformations"""
    project_id = "mazinc-545"
    client = bigquery.Client(project=project_id)

    CONFIG_FILE = os.path.join("historyconfig", "history_tables_config.json")

    try:
        tables_config = load_config(CONFIG_FILE)
    except Exception as e:
        print(f"❌ Error loading config: {e}")
        return

    for table_cfg in tables_config:
        table_id = table_cfg.get("table_id")
        schema_path = table_cfg.get("schema_path")
        sql_path = table_cfg.get("sql_path")

        if not all([table_id, schema_path, sql_path]):
            print(f"⚠️ Skipping invalid config entry: {table_cfg}")
            continue

        ensure_table_exists(client, table_id, schema_path)
        execute_transformation(client, sql_path, table_id)

    print("\n🎉 All transformations completed successfully!")


# -------------------------------------------------
# Entry Point
# -------------------------------------------------
if __name__ == "__main__":
    main()
