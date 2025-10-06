from google.cloud import kms
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding

PROJECT_ID = "blockchain-demo-474018"
LOCATION = "asia-south1"
KEY_RING = "blockchain-ring"
KEY_NAME = "blockchain-sign-key"
KEY_VERSION = "1"

# ------------------ SIGN ------------------
def sign_data(data: str) -> str:
    client = kms.KeyManagementServiceClient()
    key_path = client.crypto_key_path(PROJECT_ID, LOCATION, KEY_RING, KEY_NAME)
    
    from hashlib import sha256
    digest = sha256(data.encode("utf-8")).digest()
    
    response = client.asymmetric_sign(
        request={
            "name": f"{key_path}/cryptoKeyVersions/{KEY_VERSION}",
            "digest": {"sha256": digest}
        }
    )
    return response.signature.hex()


# ------------------ VERIFY ------------------
def verify_signature(data: str, signature_hex: str) -> bool:
    client = kms.KeyManagementServiceClient()
    key_path = client.crypto_key_path(PROJECT_ID, LOCATION, KEY_RING, KEY_NAME)
    
    # Get the public key from KMS
    public_key_response = client.get_public_key(
        request={"name": f"{key_path}/cryptoKeyVersions/{KEY_VERSION}"}
    )
    public_key_pem = public_key_response.pem.encode("utf-8")
    public_key = serialization.load_pem_public_key(public_key_pem)

    signature_bytes = bytes.fromhex(signature_hex)
    try:
        public_key.verify(
            signature_bytes,
            data.encode("utf-8"),
            padding.PKCS1v15(),
            hashes.SHA256()
        )
        return True
    except Exception:
        return False

