import firebase_admin
from firebase_admin import credentials, firestore

# ----------------------------
# Step 1: Initialize Firebase
# ----------------------------
# Place your service account JSON in the same folder and rename it
SERVICE_ACCOUNT_PATH = "blockchain-demo-firebase.json"

cred = credentials.Certificate(SERVICE_ACCOUNT_PATH)
firebase_admin.initialize_app(cred)

db = firestore.client()

# ----------------------------
# Step 2: Collections to clear
# ----------------------------
collections_to_delete = ["ledger", "transactions"]  # add more if needed

for col_name in collections_to_delete:
    col_ref = db.collection(col_name)
    docs = col_ref.stream()
    count = 0
    for doc in docs:
        print(f"Deleting {col_name} doc: {doc.id}")
        doc.reference.delete()
        count += 1
    print(f"Deleted {count} documents from '{col_name}'\n")

print("All selected data deleted successfully!")

