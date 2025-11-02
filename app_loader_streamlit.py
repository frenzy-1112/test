# Streamlit loader for encrypted app
# Security notes:
# - If this loader used the fallback XOR method it's NOT cryptographically secure.
# - For production, install 'cryptography' package and re-encrypt the payload with a strong password.
#
# Usage:
# - Set the password in Streamlit secrets:  [secrets.toml] entry: app_password = "yourpassword"
# - Or set environment variable APP_PW before running Streamlit.
# - Run: streamlit run app_loader_streamlit.py
#
import streamlit as st
import os, sys, base64, hashlib

PAYLOAD_FILE = "/mnt/data/app_encrypted_payload.bin"

def get_password():
    # 1) Check Streamlit secrets
    try:
        pw = st.secrets.get("app_password", None)
    except Exception:
        pw = None
    # 2) Check env var
    if not pw:
        pw = os.environ.get("APP_PW")
    # 3) Prompt the user interactively (first-run) - shown only if above not set
    if not pw:
        pw = st.text_input("Enter app password", type="password")
    return pw

def decrypt_and_exec(password):
    data = open(PAYLOAD_FILE, "rb").read()
    # Try to detect method
    if data.startswith(b"XORv1"):
        # Fallback XOR method
        enc = data[5:]
        key = hashlib.sha256(password.encode("utf-8")).digest()
        keystream = (key * ((len(enc) // len(key)) + 1))[:len(enc)]
        dec = bytes(a ^ b for a, b in zip(enc, keystream))
        src = dec.decode("utf-8", errors="strict")
        exec(compile(src, "<decrypted_app>", "exec"), globals())
    else:
        # Assume cryptography.Fernet (salt + token)
        try:
            from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
            from cryptography.hazmat.primitives import hashes
            from cryptography.hazmat.backends import default_backend
            from cryptography.fernet import Fernet, InvalidToken
        except Exception as e:
            st.error("Cryptography not available in loader environment. Install 'cryptography' package for secure decryption.")
            st.stop()
        salt = data[:16]
        token = data[16:]
        # derive key same as encryption: PBKDF2HMAC with SHA256, 200000 iterations
        kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=200000, backend=default_backend())
        key = base64.urlsafe_b64encode(kdf.derive(password.encode("utf-8")))
        f = Fernet(key)
        try:
            dec = f.decrypt(token)
        except InvalidToken:
            st.error("Incorrect password or corrupted payload.")
            return False
        src = dec.decode("utf-8", errors="strict")
        # Execute the decrypted source in the current process
        exec(compile(src, "<decrypted_app>", "exec"), globals())
        return True

def main():
    st.title("Encrypted Streamlit Loader")
    pw = get_password()
    if not pw:
        st.info("Enter password via Streamlit secrets 'app_password' or environment variable APP_PW, or type it below.")
        return
    with st.spinner("Decrypting app..."):
        try:
            ok = decrypt_and_exec(pw)
            if ok:
                st.success("Decrypted and executed app.")
        except Exception as e:
            st.error(f"Failed to decrypt/execute app: {e}")

if __name__ == '__main__':
    main()
