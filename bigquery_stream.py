from google.cloud import bigquery
import json

client = bigquery.Client(location="asia-south1")
dataset_id = "ledger_dataset"
table_id = "transactions"

def log_to_bigquery(txn):
    """Logs blockchain transaction to BigQuery"""
    table_ref = client.dataset(dataset_id).table(table_id)

    txn_copy = txn.copy()
    if isinstance(txn_copy.get("details"), dict):
        txn_copy["details"] = json.dumps(txn_copy["details"])

    # Only include existing table columns
    allowed_columns = ["index","id","type","details","timestamp","previous_hash","signature","hash"]
    txn_copy = {k:v for k,v in txn_copy.items() if k in allowed_columns}

    errors = client.insert_rows_json(table_ref, [txn_copy])
    if errors:
        print("BigQuery insert errors:", errors)
    else:
        print(f"Transaction logged to BigQuery: {txn_copy['id']}")

