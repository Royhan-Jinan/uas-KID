# # File utama API yang menjadi core logic dari layanan keamanan (security service)
# # Peran server dijelaskan pada soal
# # TIPS: Gunakan file .txt sederhana untuk menyimpan data-data pengguna
# from cryptography.hazmat.primitives.asymmetric import ec, padding,ed25519
# from cryptography.hazmat.primitives.ciphers.aead import AESGCM
# from cryptography.hazmat.primitives import hashes, serialization
# from fastapi import FastAPI, HTTPException, UploadFile, File, Header, Depends
# from fastapi.middleware.cors import CORSMiddleware
# from fastapi import Depends
# from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
# from cryptography.hazmat.primitives import serialization
# from typing import Optional, List
# import os
# import base64
# from datetime import datetime
# from contextlib import contextmanager

# security = HTTPBearer()

# VALID_TOKENS = {
#     "token-ahmad-123",
#     "token-jinan-456"
# }

# def verify_bearer(
#     credentials: HTTPAuthorizationCredentials = Depends(security)
# ):
#     token = credentials.credentials
#     if token not in VALID_TOKENS:
#         raise HTTPException(status_code=401, detail="Invalid Bearer token")
#     return token

# app = FastAPI(
#     title="Security Service",
#     version="1.0.0",
#     dependencies=[Depends(verify_bearer)]
# )

# # CORS middleware
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# # Fungsi contoh untuk memeriksa apakah layanan berjalan dengan baik (health check)
# @app.get("/health")
# async def health_check():
#     return {
#         "status": "Security Service is running",
#         "timestamp": datetime.now().isoformat()
#     }

# # Fungsi akses pada lokasi "root" atau "index"
# @app.get("/")
# async def get_index() -> dict:
# 	return {
# 		"message": "Hello world! Please visit http://localhost:8000/docs for API UI."
# 	}

# # Fungsi contoh untuk mengunggah file pdf
# # Akses API pada URL http://localhost:8080/upload-pdf
# @app.post("/upload-pdf")
# async def upload_pdf(file: UploadFile = File(...)):
#     fname = file.filename
#     ctype = file.content_type

#     try:
#         contents = await file.read()

#         # Wajib ada blok terindentasi setelah "with"
#         with open("secret_message.pdf", "wb") as f:
#             f.write(contents)

#     except Exception as e:
#         return {
#             "message": str(e)
#         }

#     return {
#         "message": "File uploaded!",
#         "content-type": ctype
#     }

# # Fungsi API untuk menerima public key dan memastikan keutuhan file public key yang diterima
# # TODO:
# # Lengkapi fungsi berikut untuk menerima unggahan, memeriksa keutuhan file, lalu
# # menyimpan public key milik user siapa
# # Tentukan parameters fungsi yang diperlukan untuk kebutuhan ini
# os.makedirs("keys", exist_ok=True)
# @app.post("/store")
# async def store_pubkey(username: str, pubkey: UploadFile = File(...)):
#     """
#     Menyimpan public key milik user.
#     Parameter:
#     - username: nama user
#     - pubkey: file public key (.pem)
#     """

#     try:
#         key_bytes = await pubkey.read()  

#         # Integrity check sederhana
#         if b"PUBLIC KEY" not in key_bytes:
#             raise HTTPException(status_code=400, detail="Invalid public key format")

#         save_path = f"keys/{username}.pub"
#         with open(save_path, "wb") as f:
#             f.write(key_bytes)

#         return {
#             "message": "Public key stored",
#             "username": username,
#             "path": save_path
#         }

#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))

    
# # Fungsi API untuk memverifikasi signature yang dibuat oleh seorang pengguna
# # TODO:
# # Lengkapi fungsi berikut untuk menerima signature, menghitung signature dari "tampered message"
# # Lalu kembalikan hasil perhitungan signature ke requester
# # Tentukan sendiri parameters fungsi yang diperlukan untuk kebutuhan ini
# @app.post("/verify")
# async def verify(username: str, message: str, signature: str):
#     """
#     Verifikasi signature asli + uji tampered message untuk membuktikan integritas.
#     """
#     try:
#         key_path = f"keys/{username}.pub"
#         if not os.path.exists(key_path):
#             raise HTTPException(status_code=400, detail="Public key not found")

#         with open(key_path, "rb") as f:
#             pubkey_data = f.read()
#             pubkey = serialization.load_pem_public_key(pubkey_data)

#         signature_bytes = base64.b64decode(signature)

#         try:
#             pubkey.verify(
#                 signature_bytes,
#                 message.encode(),
#                 ec.ECDSA(hashes.SHA256())
#             )
#             valid_original = True
#         except:
#             valid_original = False

#         tampered = message + "_X"  # cukup ubah 1 karakter

#         try:
#             pubkey.verify(
#                 signature_bytes,
#                 tampered.encode(),
#                 ec.ECDSA(hashes.SHA256())
#             )
#             valid_tampered = True      # Harusnya False
#         except:
#             valid_tampered = False

#         return {
#             "username": username,
#             "original_message_valid": valid_original,
#             "tampered_message_valid": valid_tampered,
#             "tampered_message_used": tampered
#         }

#     except Exception as e:
#         return {
#             "message": "Verification process failed",
#             "error": str(e)
#         }
    

# # Fungsi API untuk relay pesan ke user lain yang terdaftar
# # TODO:
# # Lengkapi fungsi berikut untuk menerima pesan yang aman ke server, 
# # untuk selanjutnya diteruskan ke penerima yang dituju (ditentukan oleh pengirim)
# # Tentukan sendiri parameters fungsi yang diperlukan untuk kebutuhan ini

# from pydantic import BaseModel
# import os

# class RelayData(BaseModel):
#     sender: str
#     receiver: str
#     ciphertext: str
#     nonce: str

# @app.post("/relay")
# async def relay(
#     data: RelayData,
#     token: str = Depends(verify_bearer)   # 👈 INI KUNCI BEARER
# ):
#     save_dir = "messages"
#     os.makedirs(save_dir, exist_ok=True)

#     save_path = f"{save_dir}/{data.receiver}.txt"

#     with open(save_path, "a") as f:
#         f.write(f"From: {data.sender}\n")
#         f.write(f"Ciphertext: {data.ciphertext}\n")
#         f.write(f"Nonce: {data.nonce}\n")
#         f.write(f"Timestamp: {datetime.now()}\n")
#         f.write("-" * 40 + "\n")

#     return {
#         "message": "Encrypted message relayed successfully",
#         "sender": data.sender,
#         "receiver": data.receiver,
#         "saved_to": save_path,
#         "authorized_token": token
#     }

# #signature pdf
# @app.post("/sign-pdf")
# async def sign_pdf(file: UploadFile = File(...)):
#     pdf_bytes = await file.read()

#     digest = hashes.Hash(hashes.SHA256())
#     digest.update(pdf_bytes)
#     pdf_hash = digest.finalize()

#     with open("punkhazard-keys/privkey_181.pem", "rb") as f:
#         privkey = serialization.load_pem_private_key(f.read(), password=None)

#     signature = privkey.sign(pdf_hash, ec.ECDSA(hashes.SHA256()))
#     signature_b64 = base64.b64encode(signature).decode()

#     # 🔹 TAMPIL DI TERMINAL
#     print("\nPDF SIGNATURE")
#     print(signature_b64)

#     return {
#         "message": "PDF signed successfully",
#         "signature": base64.b64encode(signature).decode()
#     }

# #verify pdf
# @app.post("/verify-pdf")
# async def verify_pdf(file: UploadFile = File(...), signature: str = ""):
#     pdf_bytes = await file.read()

#     digest = hashes.Hash(hashes.SHA256())
#     digest.update(pdf_bytes)
#     pdf_hash = digest.finalize()

#     with open("punkhazard-keys/pubkey_181.pem", "rb") as f:
#         pubkey = serialization.load_pem_public_key(f.read())

#     signature_bytes = base64.b64decode(signature)

#     try:
#         pubkey.verify(signature_bytes, pdf_hash, ec.ECDSA(hashes.SHA256()))
#         return {"valid": True, "message": "PDF signature valid"}
#     except:
#         return {"valid": False, "message": "PDF signature INVALID"}

# Security Service API - JWT + ECDSA + AES-GCM + Relay (FIXED)
from fastapi import FastAPI, HTTPException, UploadFile, File, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from jose import jwt, JWTError
from datetime import datetime, timedelta
import secrets, os, base64
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from typing import Optional

# JWT Config
SECRET_KEY = secrets.token_urlsafe(32)
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

app = FastAPI(title="Security Service", version="1.0.0")
security = HTTPBearer()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Users DB
USERS = {
    "ahmad": "password123",
    "jinan": "password456"
}

class LoginRequest(BaseModel):
    username: str
    password: str

class RelayData(BaseModel):
    sender: str
    receiver: str
    ciphertext: str
    nonce: str

# JWT Functions
@app.post("/login")
async def login(request: LoginRequest):
    if request.username not in USERS or USERS[request.username] != request.password:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    payload = {
        "sub": request.username,
        "exp": datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    }
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    return {"access_token": token, "token_type": "bearer"}

async def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return username
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

# Health Check
@app.get("/health")
async def health_check():
    return {"status": "Security Service is running", "timestamp": datetime.now().isoformat()}

@app.get("/")
async def get_index():
    return {"message": "Hello world! Please visit http://localhost:8000/docs for API UI."}

# Upload PDF (Protected)
@app.post("/upload-pdf")
async def upload_pdf(file: UploadFile = File(...), current_user: str = Depends(verify_token)):
    contents = await file.read()
    with open("secret_message.pdf", "wb") as f:
        f.write(contents)
    return {
        "message": "File uploaded!",
        "content-type": file.content_type,
        "user": current_user
    }

# Store Public Key (Protected)
os.makedirs("keys", exist_ok=True)
@app.post("/store")
async def store_pubkey(
    username: str, 
    pubkey: UploadFile = File(...), 
    current_user: str = Depends(verify_token)
):
    if current_user != username:
        raise HTTPException(status_code=403, detail="Unauthorized")
    
    key_bytes = await pubkey.read()
    if b"PUBLIC KEY" not in key_bytes:
        raise HTTPException(status_code=400, detail="Invalid public key format")
    
    save_path = f"keys/{username}.pub"
    with open(save_path, "wb") as f:
        f.write(key_bytes)
    
    return {
        "message": "Public key stored",
        "username": username,
        "path": save_path
    }

# ✅ FIXED VERIFY (Base64 padding + error handling)
@app.post("/verify")
async def verify(
    username: str = Query(...),
    message: str = Query(...), 
    signature: str = Query(...),
    current_user: str = Depends(verify_token)
):
    key_path = f"keys/{username}.pub"
    if not os.path.exists(key_path):
        raise HTTPException(status_code=400, detail="Public key not found")
    
    try:
        with open(key_path, "rb") as f:
            pubkey = serialization.load_pem_public_key(f.read())
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid public key: {str(e)}")
    
    # 🆕 FIXED: Base64 padding + validation
    try:
        # Tambah padding jika perlu (4 - len % 4)
        padding_needed = (4 - len(signature) % 4) % 4
        signature_padded = signature + '=' * padding_needed
        signature_bytes = base64.b64decode(signature_padded)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid signature format: {str(e)}")
    
    # Original message verification
    try:
        pubkey.verify(signature_bytes, message.encode(), ec.ECDSA(hashes.SHA256()))
        valid_original = True
    except:
        valid_original = False
    
    # Tampered message verification
    tampered = message + "_X"
    try:
        pubkey.verify(signature_bytes, tampered.encode(), ec.ECDSA(hashes.SHA256()))
        valid_tampered = True
    except:
        valid_tampered = False
    
    return {
        "username": username,
        "original_message_valid": valid_original,
        "tampered_message_valid": valid_tampered,
        "tampered_message_used": tampered
    }

# Relay Message (Protected)
os.makedirs("messages", exist_ok=True)
@app.post("/relay")
async def relay(data: RelayData, current_user: str = Depends(verify_token)):
    if current_user != data.sender:
        raise HTTPException(status_code=403, detail="Unauthorized")
    
    save_path = f"messages/{data.receiver}.txt"
    with open(save_path, "a") as f:
        f.write(f"From: {data.sender}\n")
        f.write(f"Ciphertext: {data.ciphertext}\n")
        f.write(f"Nonce: {data.nonce}\n")
        f.write(f"Timestamp: {datetime.now()}\n")
        f.write("-" * 40 + "\n")
    
    return {
        "message": "Encrypted message relayed successfully",
        "sender": data.sender,
        "receiver": data.receiver,
        "saved_to": save_path
    }

# Protected Test
@app.get("/protected")
async def protected(current_user: str = Depends(verify_token)):
    return {"message": "Protected endpoint OK", "user": current_user}

# PDF Sign (Protected)
@app.post("/sign-pdf")
async def sign_pdf(file: UploadFile = File(...), current_user: str = Depends(verify_token)):
    pdf_bytes = await file.read()
    
    digest = hashes.Hash(hashes.SHA256())
    digest.update(pdf_bytes)
    pdf_hash = digest.finalize()
    
    with open("punkhazard-keys/privkey_181.pem", "rb") as f:
        privkey = serialization.load_pem_private_key(f.read(), password=None)
    
    signature = privkey.sign(pdf_hash, ec.ECDSA(hashes.SHA256()))
    signature_b64 = base64.b64encode(signature).decode()
    
    return {
        "message": "PDF signed successfully",
        "signature": signature_b64,
        "user": current_user
    }

# PDF Verify (Protected)
@app.post("/verify-pdf")
async def verify_pdf(
    file: UploadFile = File(...), 
    signature: str = Query(""), 
    current_user: str = Depends(verify_token)
):
    pdf_bytes = await file.read()
    
    digest = hashes.Hash(hashes.SHA256())
    digest.update(pdf_bytes)
    pdf_hash = digest.finalize()
    
    with open("punkhazard-keys/pubkey_181.pem", "rb") as f:
        pubkey = serialization.load_pem_public_key(f.read())
    
    signature_bytes = base64.b64decode(signature + '=' * ((4 - len(signature) % 4) % 4))
    
    try:
        pubkey.verify(signature_bytes, pdf_hash, ec.ECDSA(hashes.SHA256()))
        return {"valid": True, "message": "PDF signature valid", "user": current_user}
    except:
        return {"valid": False, "message": "PDF signature INVALID"}
