from google.cloud import bigquery
from google.api_core.exceptions import NotFound
import json
import os

def load_config(config_path: str):
    """Load table configurations from JSON file"""
    with open(config_path, "r") as f:
        return json.load(f)


def create_and_load_table(client, table_cfg):

    """Create table (if missing) and load data from CSV"""
    table_id = table_cfg["table_id"]
    schema_path = table_cfg["schema_path"]
    csv_path = table_cfg["csv_path"]
    write_mode = table_cfg.get("write_disposition", "WRITE_APPEND")

    print(f"\n🚀 Processing table: {table_id}")

    schema = client.schema_from_json(schema_path)

    try:
        table = client.get_table(table_id)
        print(f"✅ Table already exists: {table_id}")
    except NotFound:
        table = bigquery.Table(table_id, schema=schema)
        client.create_table(table)
        print(f"✅ Created new table: {table_id}")
    
    # Load CSV into table
    job_config = bigquery.LoadJobConfig(
    # To use the schema you loaded pass it into the
    # LoadJobConfig constructor.
        schema=schema,
        skip_leading_rows=1,
        source_format=bigquery.SourceFormat.CSV,
        write_disposition=write_mode,
    )
    # Pass the job_config object to the load_table_from_file,
    # load_table_from_json, or load_table_from_uri method
    # to use the schema on a new table.
    print(f"📥 Loading data from {csv_path} ...")
    load_job = client.load_table_from_uri(
        csv_path, table_id, job_config=job_config
    )
    load_job.result()
    destination_table = client.get_table(table_id)
    print(f"Loaded {destination_table.num_rows} rows to {table_id}.") 

def main():
    """Main entry point"""
    project_id = "mazinc-545"
    client = bigquery.Client(project=project_id)

    config_path = os.path.join("config", "tables_config.json")
    table_configs = load_config(config_path)

    print(f"🔍 Loaded {len(table_configs)} table configurations.")

    for cfg in table_configs:
        create_and_load_table(client, cfg)

    print("\n🎉 All tables created and data loaded successfully!")

if __name__ == "__main__":
    main()        
