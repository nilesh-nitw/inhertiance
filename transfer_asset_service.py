# transfer_asset_service.py

import uuid, datetime, json
from decimal import Decimal
from app_helpers import calculate_hash, sign_data, ledger_ref, log_to_bigquery  # import your helpers

# ---------------- Helper Functions ----------------

def parse_valuation(valuation_str):
    try:
        currency, value = valuation_str.split(" ")
        return currency, Decimal(value)
    except Exception as e:
        raise ValueError(f"Invalid valuation format: {valuation_str}") from e

def validate_heirs(heirs):
    total_share = sum(heir.get("share", 0) for heir in heirs)
    if round(total_share, 2) != 1.0:
        raise ValueError("Total heirs shares must sum to 1.0")

def save_block_unique(block, asset_id, transfer_date):
    doc_id = f"{asset_id}_{transfer_date}"
    ledger_ref.document(doc_id).set(block)
    log_to_bigquery(block)

# ---------------- Main Function ----------------

def transfer_asset_logic(data):
    # Validate required fields
    required_fields = ["property_id", "property_type", "owner", "heirs", "transfer_date", "valuation"]
    for field in required_fields:
        if field not in data:
            raise ValueError(f"{field} is required")

    currency, total_valuation = parse_valuation(data["valuation"])
    total_tokens = data.get("total_tokens", int(total_valuation))
    validate_heirs(data["heirs"])

    heirs_list = []
    for heir in data["heirs"]:
        tokens = round(total_tokens * heir["share"], 2)
        valuation = round(total_valuation * heir["share"], 2)
        heirs_list.append({
            "name": heir["name"],
            "share": heir["share"],
            "tokens": float(tokens),
            "valuation": float(valuation),
            "currency": currency
        })

    details = {
        "asset_id": data["property_id"],
        "asset_type": data["property_type"],
        "owner": data["owner"],
        "heirs": heirs_list,
        "transfer_date": data["transfer_date"],
        "metadata": {
            "document_hash": data.get("document_hash"),
            "valuation": float(total_valuation),
            "total_tokens": total_tokens,
            "currency": currency
        }
    }

    # Create blockchain block
    last_block = list(ledger_ref.order_by("index", direction="DESCENDING").limit(1).stream())
    last_block = last_block[0].to_dict() if last_block else None
    index = last_block["index"] + 1 if last_block else 0
    prev_hash = last_block["hash"] if last_block else "0" * 64

    block = {
        "index": index,
        "id": str(uuid.uuid4())[:8],
        "type": "TRANSFER_ASSET",
        "details": details,
        "timestamp": datetime.datetime.utcnow().strftime("%a, %d %b %Y %H:%M:%S GMT"),
        "previous_hash": prev_hash
    }

    block["signature"] = sign_data(json.dumps(details, sort_keys=True))
    block["hash"] = calculate_hash(block)

    save_block_unique(block, data["property_id"], data["transfer_date"])

    return block

