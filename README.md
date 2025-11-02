# Encrypted Streamlit App

This repository contains an **encrypted Streamlit app payload** and a loader that decrypts it at runtime.

Files:
- `app_encrypted_payload.bin` — encrypted payload (contains original `app.py`)
- `app_loader_streamlit.py` — Streamlit loader that asks for a password (via Streamlit Secrets or env var) and then decrypts & executes the app.
- `reencrypt_payload.py` — helper script to re-encrypt the original `app.py` with a new password (if you have `app.py` locally).
- `.gitignore` — recommended ignores.

## How to deploy (Streamlit Cloud)
1. Push this repository to GitHub.
2. On Streamlit Cloud, create a new app and connect it to this GitHub repository.
3. Add the secret `app_password` in Streamlit Cloud Secrets (not in code).
4. Start the app with the main file: `app_loader_streamlit.py`.

## Security notes
- **DO NOT** store your password in the repo. Use Streamlit Secrets or environment variables.
- Re-encrypt the payload locally with a strong password before pushing if the payload in this repo uses a placeholder password.
- Once decrypted at runtime the source exists in memory — secure your host.

## Re-encrypting payload (local)
If you have the original `app.py`, use `reencrypt_payload.py` to create a new `app_encrypted_payload.bin` encrypted with your password (requires `cryptography`).
