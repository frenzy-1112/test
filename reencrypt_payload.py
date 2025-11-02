# reencrypt_payload.py
# Usage: put your original app.py in same folder, then run:
#   pip install cryptography
#   python reencrypt_payload.py
from pathlib import Path
import os, base64, getpass
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend
from cryptography.fernet import Fernet

src_path = Path("app.py")
if not src_path.exists():
    raise SystemExit("Put original app.py in this folder before running.")

pw = getpass.getpass("Enter new strong password: ").encode("utf-8")
salt = os.urandom(16)
kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=200000, backend=default_backend())
key = base64.urlsafe_b64encode(kdf.derive(pw))
f = Fernet(key)
token = f.encrypt(src_path.read_bytes())
out_path = Path("app_encrypted_payload.bin")
out_path.write_bytes(salt + token)
print("Wrote", out_path)
