# ------------------------------------------------------------
# Free Fire Account Info API — Credit: @SENKU_CODEX
# ------------------------------------------------------------

from flask import Flask, jsonify, request
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
import binascii
import requests
import uid_generator_pb2
from data_pb2 import AccountPersonalShowInfo
from google.protobuf.json_format import MessageToDict
import threading
import time
import os

app = Flask(__name__)

jwt_token = None
jwt_lock = threading.Lock()

# ---------------- JWT ----------------
def extract_token_from_response(data):
    if isinstance(data, dict) and "token" in data:
        return data["token"]
    return None

def get_jwt_token(region):
    global jwt_token
    url = "https://access-to-jwt-alpha.vercel.app/token"
    try:
        res = requests.get(url, timeout=10).json()
        token = extract_token_from_response(res)
        if token:
            jwt_token = token
            return token
    except Exception as e:
        print("JWT Error:", e)
    return None

def ensure_jwt(region):
    global jwt_token
    if not jwt_token:
        return get_jwt_token(region)
    return jwt_token

# ---------------- AES ----------------
def encrypt(hex_data):
    key = b"Yg&tc%DEuh6%Zc^8"
    iv = b"6oyZDr22E3ychjM%"
    cipher = AES.new(key, AES.MODE_CBC, iv)
    padded = pad(bytes.fromhex(hex_data), AES.block_size)
    return binascii.hexlify(cipher.encrypt(padded)).decode()

# ---------------- API ----------------
def call_api(data, region):
    token = ensure_jwt(region)
    url = "https://client.ind.freefiremobile.com/GetPlayerPersonalShow"
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/x-www-form-urlencoded"
    }

    res = requests.post(url, headers=headers, data=bytes.fromhex(data))
    return res.content.hex()

# ---------------- ROUTES ----------------
@app.route("/")
def home():
    return jsonify({
        "message": "API Running 🔥",
        "endpoint": "/info?uid=UID&region=IND"
    })

@app.route("/info")
def info():
    try:
        uid = request.args.get("uid")
        region = request.args.get("region", "IND")

        if not uid:
            return jsonify({"error": "UID required"})

        msg = uid_generator_pb2.uid_generator()
        msg.saturn_ = int(uid)
        msg.garena = 1

        hex_data = binascii.hexlify(msg.SerializeToString()).decode()
        encrypted = encrypt(hex_data)

        response = call_api(encrypted, region)

        pb = AccountPersonalShowInfo()
        pb.ParseFromString(bytes.fromhex(response))

        return jsonify(MessageToDict(pb))

    except Exception as e:
        return jsonify({"error": str(e)})

@app.route("/favicon.ico")
def favicon():
    return "", 404

# ---------------- MAIN ----------------
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)