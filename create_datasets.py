from google.cloud import bigquery
import json
import os

def load_dataset_config(config_path: str):
    """Load dataset configuration JSON."""
    with open(config_path, "r") as f:
        return json.load(f)


def create_dataset(client, dataset_id: str, location: str = "US", description: str = ""):
    """Create a BigQuery dataset if it doesn’t exist."""
    dataset_ref = client.dataset(dataset_id)
    try:
        client.get_dataset(dataset_ref)
        print(f"✅ Dataset '{dataset_id}' already exists.")
    except Exception:
        dataset = bigquery.Dataset(dataset_ref)
        dataset.location = location
        dataset.description = description
        client.create_dataset(dataset)
        print(f"✅ Created dataset '{dataset_id}' in location '{location}'.")


def main():
    # Initialize BigQuery client
    client = bigquery.Client()

    # Path to config file
    config_path = os.path.join("config", "datasets_config.json")

    # Load dataset configurations
    dataset_configs = load_dataset_config(config_path)

    # Create each dataset
    for cfg in dataset_configs:
        create_dataset(
            client=client,
            dataset_id=cfg["dataset_id"],
            location=cfg.get("location", "US"),
            description=cfg.get("description", "")
        )

if __name__ == "__main__":
    main()
