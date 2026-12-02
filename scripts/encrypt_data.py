"""
Versleutelt data/dashboard-data.json naar data/dashboard-data.enc.json (AES-256-GCM).
De sleutel wordt afgeleid uit gebruikersnaam + wachtwoord (PBKDF2-SHA256, 250.000 rondes).
Alleen het versleutelde bestand hoort in de repository; zonder de inloggegevens is de data onleesbaar.

Gebruik:
  DASHBOARD_USER=... DASHBOARD_PASSWORD=... python3 scripts/encrypt_data.py
"""
import os, json, base64
from pathlib import Path
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

ROOT = Path(__file__).parent.parent
user = os.environ['DASHBOARD_USER'].strip().lower()
pw = os.environ['DASHBOARD_PASSWORD']
salt, iv = os.urandom(16), os.urandom(12)
ITER = 250_000
key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITER).derive(f'{user}:{pw}'.encode())
plain = (ROOT / 'data' / 'dashboard-data.json').read_bytes()
ct = AESGCM(key).encrypt(iv, plain, None)
b = lambda x: base64.b64encode(x).decode()
(ROOT / 'data' / 'dashboard-data.enc.json').write_text(json.dumps({'v': 1, 'iter': ITER, 'salt': b(salt), 'iv': b(iv), 'ct': b(ct)}))
print('versleuteld:', len(ct), 'bytes')
