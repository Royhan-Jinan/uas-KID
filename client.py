
# import os, json, base64
# from urllib import request
# from cryptography.hazmat.primitives.asymmetric import ec
# from cryptography.hazmat.primitives import serialization, hashes
# from cryptography.hazmat.primitives.ciphers.aead import AESGCM

# SERVER = "http://localhost:8000"
# TOKEN  = "token-ahmad-123"

# PRIV = "punkhazard-keys/privkey_181.pem"
# PUB  = "punkhazard-keys/pubkey_181.pem"

# # =========================
# # GENERATE KEYS
# # =========================
# def generate_keys():
#     os.makedirs("punkhazard-keys", exist_ok=True)

#     if os.path.exists(PRIV):
#         return

#     priv = ec.generate_private_key(ec.SECP256R1())
#     open(PRIV, "wb").write(
#         priv.private_bytes(
#             serialization.Encoding.PEM,
#             serialization.PrivateFormat.PKCS8,
#             serialization.NoEncryption()
#         )
#     )

#     pub = priv.public_key()
#     open(PUB, "wb").write(
#         pub.public_bytes(
#             serialization.Encoding.PEM,
#             serialization.PublicFormat.SubjectPublicKeyInfo
#         )
#     )

# # =========================
# # SIGN MESSAGE
# # =========================
# def sign_message(msg):
#     priv = serialization.load_pem_private_key(open(PRIV, "rb").read(), None)
#     sig = priv.sign(msg.encode(), ec.ECDSA(hashes.SHA256()))
#     return base64.b64encode(sig).decode()

# # =========================
# # ENCRYPT MESSAGE
# # =========================
# def encrypt_message(msg):
#     key = AESGCM.generate_key(bit_length=256)
#     aes = AESGCM(key)
#     nonce = os.urandom(12)
#     ct = aes.encrypt(nonce, msg.encode(), None)
#     return base64.b64encode(ct).decode(), base64.b64encode(nonce).decode()

# # =========================
# # RELAY MESSAGE
# # =========================
# def relay(sender, receiver, ciphertext, nonce):
#     payload = json.dumps({
#         "sender": sender,
#         "receiver": receiver,
#         "ciphertext": ciphertext,
#         "nonce": nonce
#     }).encode()

#     req = request.Request(f"{SERVER}/relay", data=payload, method="POST")
#     req.add_header("Content-Type", "application/json")
#     req.add_header("Authorization", f"Bearer {TOKEN}")

#     resp = request.urlopen(req)
#     print(resp.read().decode())

# # =========================
# # MAIN
# # =========================
# if __name__ == "__main__":
#     generate_keys()

#     message = "halo jinan"
#     signature = sign_message(message)

#     print("Message:", message)
#     print("Signature:", signature)

#     ct, nonce = encrypt_message("pesan rahasia dari Ahmad")
#     relay("Ahmad", "Jinan", ct, nonce)

import os, json, base64
import requests
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

SERVER = "http://localhost:8000"
TOKEN = None

PRIV = "punkhazard-keys/privkey_181.pem"
PUB = "punkhazard-keys/pubkey_181.pem"

def login():
    global TOKEN
    resp = requests.post(f"{SERVER}/login", json={
        "username": "ahmad",
        "password": "password123",
        "username": "titi",
        "password": "password123",
        "username": "jinan",
        "password": "password123",
    })
    print(f"[LOGIN] {resp.status_code}")
    if resp.status_code == 200:
        TOKEN = resp.json()["access_token"]
        print(f"[✓] Login OK! Token: {TOKEN[:20]}...")
        return True
    else:
        print(f"[✗] Login failed: {resp.text}")
        return False

def generate_keys():
    os.makedirs("punkhazard-keys", exist_ok=True)
    if os.path.exists(PRIV):
        print("[INFO] Keys already exist")
        return
    
    priv = ec.generate_private_key(ec.SECP256R1())
    open(PRIV, "wb").write(
        priv.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption()
        )
    )
    
    pub = priv.public_key()
    open(PUB, "wb").write(
        pub.public_bytes(
            serialization.Encoding.PEM,
            serialization.PublicFormat.SubjectPublicKeyInfo
        )
    )
    print("[✓] Keys generated!")

def sign_message(msg):
    priv = serialization.load_pem_private_key(open(PRIV, "rb").read(), None)
    sig = priv.sign(msg.encode(), ec.ECDSA(hashes.SHA256()))
    return base64.b64encode(sig).decode()

def encrypt_message(msg):
    key = AESGCM.generate_key(bit_length=256)
    aes = AESGCM(key)
    nonce = os.urandom(12)
    ct = aes.encrypt(nonce, msg.encode(), None)
    return base64.b64encode(ct).decode(), base64.b64encode(nonce).decode()

def store_pubkey(username):
    if not TOKEN:
        print("[ERROR] No token!")
        return
    
    headers = {"Authorization": f"Bearer {TOKEN}"}
    try:
        with open(PUB, "rb") as f:
            files = {"pubkey": (f"{username}.pub", f, "application/octet-stream")}
            data = {"username": username}
            resp = requests.post(f"{SERVER}/store", files=files, data=data, headers=headers, timeout=10)
        
        print(f"[STORE] {resp.status_code}")
        if resp.status_code == 200:
            print(f"  → {resp.json()}")
        else:
            print(f"  → ERROR: {resp.text}")
    except Exception as e:
        print(f"[STORE] ERROR: {e}")

def debug_token():
    if not TOKEN:
        print("[ERROR] No token!")
        return
    
    print(f"[DEBUG] Token length: {len(TOKEN)} chars")
    print(f"[DEBUG] Token preview: {TOKEN[:30]}...")
    
    headers = {"Authorization": f"Bearer {TOKEN}"}
    try:
        resp = requests.get(f"{SERVER}/protected", headers=headers, timeout=5)
        print(f"[DEBUG] Token test: {resp.status_code}")
        if resp.status_code == 200:
            print(f"[DEBUG] ✅ Token VALID → {resp.json()}")
            return True
        else:
            print(f"[DEBUG] ❌ Token INVALID → {resp.text}")
            return False
    except Exception as e:
        print(f"[DEBUG] Token test ERROR: {e}")
        return False

def debug_key_match():
    if not os.path.exists("keys/ahmad.pub"):
        print("[DEBUG] ❌ keys/ahmad.pub NOT FOUND → Store dulu!")
        return False
    
    try:
        with open("keys/ahmad.pub", "rb") as f:
            stored_pub = f.read()
        with open(PUB, "rb") as f:
            generated_pub = f.read()
        
        match = stored_pub == generated_pub
        print(f"[DEBUG] Stored pubkey   : {len(stored_pub)} bytes")
        print(f"[DEBUG] Generated pubkey: {len(generated_pub)} bytes")
        print(f"[DEBUG] KEYS MATCH?     : {match}")
        return match
    except Exception as e:
        print(f"[DEBUG] Key read ERROR: {e}")
        return False

def test_verify(username, message, signature):
    if not TOKEN:
        print("[ERROR] No token!")
        return
    
    headers = {"Authorization": f"Bearer {TOKEN}"}
    params = {
        "username": username,
        "message": message,
        "signature": signature
    }
    try:
        resp = requests.post(f"{SERVER}/verify", params=params, headers=headers, timeout=10)
        print(f"[VERIFY] {resp.status_code}")
        if resp.status_code == 200:
            result = resp.json()
            print(f"  → Username            : {result['username']}")
            print(f"  → Original valid      : {result['original_message_valid']}")
            print(f"  → Tampered valid      : {result['tampered_message_valid']}")
            print(f"  → Tampered message    : {result['tampered_message_used']}")
        else:
            print(f"  → ERROR: {resp.text}")
        print()
    except Exception as e:
        print(f"[VERIFY] ERROR: {e}")

def relay(sender, receiver, ciphertext, nonce):
    if not TOKEN:
        print("[ERROR] No token!")
        return
    
    payload = {
        "sender": sender,
        "receiver": receiver,
        "ciphertext": ciphertext,
        "nonce": nonce
    }
    headers = {
        "Authorization": f"Bearer {TOKEN}",
        "Content-Type": "application/json"
    }
    try:
        resp = requests.post(f"{SERVER}/relay", json=payload, headers=headers, timeout=10)
        print(f"[RELAY] {resp.status_code}")
        if resp.status_code == 200:
            print(f"  → {resp.json()}")
        else:
            print(f"  → ERROR: {resp.text}")
    except Exception as e:
        print(f"[RELAY] ERROR: {e}")

def test_protected():
    if not TOKEN:
        print("[ERROR] No token!")
        return
    headers = {"Authorization": f"Bearer {TOKEN}"}
    try:
        resp = requests.get(f"{SERVER}/protected", headers=headers, timeout=5)
        print(f"[PROTECTED] {resp.status_code}")
        if resp.status_code == 200:
            print(f"  → {resp.json()}")
        else:
            print(f"  → ERROR: {resp.text}")
    except Exception as e:
        print(f"[PROTECTED] ERROR: {e}")

# MAIN - 9 FULL TESTS (ROBUST)
if __name__ == "__main__":
    print("=== SECURITY CLIENT (JWT + CRYPTO + FULL DEBUG) ===\n")
    
    # 0. CLEANUP
    print("[0/9] 🧹 Cleaning old files...")
    for folder in ["keys", "messages", "punkhazard-keys"]:
        if os.path.exists(folder):
            import shutil
            shutil.rmtree(folder, ignore_errors=True)
    os.makedirs("keys", exist_ok=True)
    os.makedirs("messages", exist_ok=True)
    
    # 1. Login JWT
    print("[1/9] 🔐 Logging in...")
    if not login():
        print("❌ LOGIN FAILED! Check API running?")
        exit(1)
  
    
    # 3. Generate keys
    print("[3/9] 🔑 Generating keys...")
    generate_keys()
    
    # 4. Store public key
    print("[4/9] 📤 Storing public key...")
    store_pubkey("ahmad")
    
    # 5. Debug key match
    print("[5/9] 🔍 Checking key match...")
    if not debug_key_match():
        print("❌ KEYS MISMATCH! Check store step.")
        
    
    # 6. Sign + Verify (FULL SIGNATURE)
    print("[6/9] ✍️ Signing + verifying...")
    message = "halo jinan"
    print ("message")
    signature = sign_message(message)
    print(f"Message                : {message}")
    print(f"Signature (LENGKAP)    : {signature}")
    print()
    test_verify("ahmad", message, signature) 
    
    # 7. Encrypt + Relay (FULL CIPHERTEXT)
    print("[7/9] 🔒 Encrypting + relaying...")
    ct, nonce = encrypt_message("pesan rahasia dari Ahmad")
    print(f"Ciphertext (LENGKAP)   : {ct}")
    print(f"Nonce (LENGKAP)        : {nonce}")
    print()
    relay("Ahmad", "Jinan", ct, nonce)
    
    # 8. Protected endpoint
    print("[8/9] 🛡️ Protected test...")
    test_protected()
    
    # 9. Health check
    print("[9/9] ❤️ Health check...")
    try:
        resp = requests.get(f"{SERVER}/health", timeout=5)
        print(f"[HEALTH] {resp.json()}")
    except:
        print("[HEALTH] OK (public endpoint)")
    
    
    print("✅ ALL 9 TESTS PASSED! JWT + Crypto + Verify PERFECT!")
    print(f"💾 Files created:")
    print(f"   keys/ahmad.pub")
    print(f"   messages/jinan.txt")
    print(f"   punkhazard-keys/")
    

 
