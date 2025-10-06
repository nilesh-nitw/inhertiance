from flask import Flask, request, jsonify
from google.cloud import firestore
from flask_cors import CORS
from bigquery_stream import log_to_bigquery
from kms_utils import sign_data
import uuid, datetime, json, hashlib


app = Flask(__name__)
CORS(app)

db = firestore.Client()
ledger_ref = db.collection('ledger')
balances_ref = db.collection('balances')

# 🏦 Initial treasury values
INITIAL_BALANCES = {
    "USD": 1000000,
    "INR": 50000000,
    "EUR": 800000
}

# 🌍 Simulated exchange rates
EXCHANGE_RATES = {
    "USD": {"INR": 83.0, "EUR": 0.93},
    "INR": {"USD": 1/83.0, "EUR": 0.011},
    "EUR": {"USD": 1.07, "INR": 91.0}
}

# ---------------- Helper Functions ----------------

def init_treasury():
    for currency, amount in INITIAL_BALANCES.items():
        doc = balances_ref.document(currency).get()
        if not doc.exists:
            balances_ref.document(currency).set({"balance": amount})
            print(f"Initialized {currency} with {amount}")

def get_balance(currency):
    doc = balances_ref.document(currency).get()
    if doc.exists:
        return doc.to_dict().get("balance", 0)
    return 0

def update_balance(currency, new_balance):
    balances_ref.document(currency).set({"balance": new_balance})

# Blockchain utilities
def get_last_block():
    docs = list(ledger_ref.order_by("index", direction=firestore.Query.DESCENDING).limit(1).stream())
    return docs[0].to_dict() if docs else None

def calculate_hash(block):
    block_string = json.dumps(block, sort_keys=True).encode()
    return hashlib.sha256(block_string).hexdigest()

def create_block(txn_type, details):
    last_block = get_last_block()
    index = last_block["index"] + 1 if last_block else 0
    prev_hash = last_block["hash"] if last_block else "0" * 64

    block = {
        "index": index,
        "id": str(uuid.uuid4())[:8],
        "type": txn_type,
        "details": details,
        "timestamp": datetime.datetime.utcnow().strftime("%a, %d %b %Y %H:%M:%S GMT"),
        "previous_hash": prev_hash
    }

    # Sign and hash
    block["signature"] = sign_data(json.dumps(details, sort_keys=True))
    block["hash"] = calculate_hash(block)
    return block

def save_block(block):
    ledger_ref.document(block["id"]).set(block)
    log_to_bigquery(block)

# ---------------- Routes ----------------

@app.route('/')
def home():
    return jsonify({"message": "Blockchain Settlement API Running with Immutable Ledger"})
# ---------------- Transfer Asset Logic ----------------
def transfer_asset_logic(data):
    """
    Handles the transfer of inheritance assets as digital tokens to heirs in any currency.
    Prevents duplicate property_id entries.
    """

    # --- Validate input ---
    required_fields = ["property_id", "heirs", "valuation", "currency"]
    for field in required_fields:
        if field not in data:
            raise ValueError(f"Missing required field: {field}")

    property_id = data["property_id"]

    # --- Prevent duplicate property_id ---
    existing_blocks = ledger_ref.where("details.property_id", "==", property_id).limit(1).stream()
    if any(existing_blocks):
        raise ValueError(f"Property '{property_id}' already exists in the ledger and cannot be transferred again.")

    # --- Validate shares sum ---
    total_share = sum([heir.get("share", 0) for heir in data["heirs"]])
    if round(total_share, 2) != 1.0:
        raise ValueError(f"Heirs' shares must sum to 1. Current sum: {total_share}")

    # --- Currency and valuation ---
    currency = data["currency"].upper()
    try:
        total_valuation = float(data["valuation"])
    except ValueError:
        raise ValueError("Valuation must be numeric")

    total_tokens = data.get("total_tokens", 100)

    heirs_list = []
    for heir in data["heirs"]:
        tokens = round(total_tokens * heir["share"], 2)
        valuation = round(total_valuation * heir["share"], 2)
        heirs_list.append({
            "name": heir["name"],
            "share": heir["share"],
            "tokens": tokens,
            "valuation": valuation,
            "currency": currency
        })

    details = {
        "property_id": property_id,
        "property_type": data.get("property_type", ""),
        "owner": data.get("owner", ""),
        "heirs": heirs_list,
        "transfer_date": data.get("transfer_date", str(datetime.datetime.utcnow())),
        "document_hash": data.get("document_hash", ""),
        "currency": currency,
        "total_tokens": total_tokens,
        "total_valuation": total_valuation
    }

    # --- Create blockchain block ---
    block = create_block("TRANSFER_ASSET", details)
    save_block(block)

    return block

# 🏠 Transfer Inheritance Assets as Digital Tokens
@app.route('/transfer-asset', methods=['POST'])
def transfer_asset():
    try:
        data = request.get_json()
        block = transfer_asset_logic(data)
        return jsonify({
            "message": f"Asset {data['property_id']} transferred to heirs",
            "block": block
        })
    except ValueError as ve:
        return jsonify({"error": str(ve)}), 400
    except Exception as e:
        return jsonify({"error": f"Unexpected error: {str(e)}"}), 500


# 💰 Issue tokens
@app.route('/issue', methods=['POST'])
def issue_tokens():
    data = request.get_json()
    currency = data["currency"]
    amount = float(data["amount"])

    current_balance = get_balance(currency)
    new_balance = current_balance + amount
    update_balance(currency, new_balance)

    block = create_block("ISSUE", data)
    save_block(block)

    return jsonify({
        "message": f"Issued {amount} {currency}. New balance: {new_balance}",
        "block": block
    })

# 🔄 Swap tokens
@app.route('/swap', methods=['POST'])
def swap_tokens():
    data = request.get_json()
    from_currency = data["from_currency"]
    to_currency = data["to_currency"]
    amount = float(data["amount"])

    rate = EXCHANGE_RATES.get(from_currency, {}).get(to_currency)
    if not rate:
        return jsonify({"error": "Unsupported currency pair"}), 400

    converted_amount = round(amount * rate, 2)
    from_balance = get_balance(from_currency)
    if from_balance < amount:
        return jsonify({"error": f"Insufficient {from_currency} balance"}), 400

    update_balance(from_currency, from_balance - amount)
    to_balance = get_balance(to_currency) + converted_amount
    update_balance(to_currency, to_balance)

    block = create_block("SWAP", {
        "from_currency": from_currency,
        "to_currency": to_currency,
        "amount": amount,
        "rate": rate,
        "converted_amount": converted_amount
    })
    save_block(block)

    return jsonify({
        "message": f"Swap successful: {amount} {from_currency} → {converted_amount} {to_currency} at rate {rate}",
        "block": block
    })

# 📜 View full ledger
@app.route('/ledger', methods=['GET'])
def get_ledger():
    txns = [doc.to_dict() for doc in ledger_ref.order_by("index").stream()]
    return jsonify({"ledger": txns})

# ✅ Verify entire blockchain integrity
@app.route('/verify-chain', methods=['GET'])
def verify_chain():
    docs = [doc.to_dict() for doc in ledger_ref.order_by("index").stream()]
    for i in range(1, len(docs)):
        prev_hash = docs[i-1]["hash"]
        if docs[i]["previous_hash"] != prev_hash:
            return jsonify({
                "status": "FAILED",
                "error": f"Block {docs[i]['index']} has invalid previous_hash"
            })
        recalculated_hash = calculate_hash({k: v for k, v in docs[i].items() if k != "hash"})
        if recalculated_hash != docs[i]["hash"]:
            return jsonify({
                "status": "FAILED",
                "error": f"Block {docs[i]['index']} hash mismatch"
            })
    return jsonify({"status": "SUCCESS", "message": "Blockchain integrity verified ✅"})

# 🔄 Revalue an existing asset
@app.route('/revalue-asset', methods=['POST'])
def revalue_asset():
    data = request.get_json()
    property_id = data.get("property_id")
    new_total_value = float(data.get("new_total_value"))

    if not property_id or not new_total_value:
        return jsonify({"error": "property_id and new_total_value are required"}), 400

    # Find last transfer block for this property
    ledger_docs = [doc.to_dict() for doc in ledger_ref.order_by("index", direction=firestore.Query.DESCENDING).stream()]
    last_transfer = None
    for doc in ledger_docs:
        if doc["type"] == "TRANSFER_ASSET" and doc["details"]["property_id"] == property_id:
            last_transfer = doc
            break

    if not last_transfer:
        return jsonify({"error": "Property not found in ledger"}), 404

    # Calculate new valuation per heir based on token share
    heirs_list = []
    total_tokens = sum([heir["tokens"] for heir in last_transfer["details"]["heirs"]])
    for heir in last_transfer["details"]["heirs"]:
        new_valuation = round(new_total_value * (heir["tokens"] / total_tokens), 2)
        heirs_list.append({
            "name": heir["name"],
            "tokens": heir["tokens"],
            "valuation": new_valuation
        })

    # Create revaluation block
    details = {
        "property_id": property_id,
        "previous_total_value": sum([heir["valuation"] for heir in last_transfer["details"]["heirs"]]),
        "new_total_value": new_total_value,
        "heirs": heirs_list,
        "revaluation_date": datetime.datetime.utcnow().strftime("%a, %d %b %Y %H:%M:%S GMT")
    }

    block = create_block("REVALUATION", details)
    save_block(block)

    return jsonify({
        "message": f"Property {property_id} revalued to {new_total_value}",
        "block": block
    })


# 💵 View balances
@app.route('/balances', methods=['GET'])
def get_balances():
    docs = balances_ref.stream()
    balances = {doc.id: doc.to_dict()["balance"] for doc in docs}
    return jsonify({"balances": balances})

if __name__ == '__main__':
    init_treasury()
    app.run(host='0.0.0.0', port=8080)

