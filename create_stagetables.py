from google.cloud import bigquery

table_id = "mazinc-545.mazinc_srbp_stage.srbp_fundscash"
schema_path = "/Users/skabdulmazeed/Developer/pythonscripthandling/config/fundcash_schema.json"

def create_stagetables(client, table_id: str, schema_path: str, timeout: int = 30):
    try:
        client.get_table(table_id)
        print(f"✅ Table already exists: {table_id}")
    except Exception:
        # To load a schema file use the schema_from_json method.
        schema = client.schema_from_json(schema_path)
        table = bigquery.Table(table_id, schema=schema)
        table = client.create_table(table, timeout=timeout)  # API request
        print(f"Created table {table_id}.")

def main():
    """ this method is used to execute the file """
    
    client = bigquery.Client()
    print("🔍 Using project:", client.project)
    create_stagetables(client=client, table_id=table_id, schema_path=schema_path)

if __name__ == "__main__":
    main()


