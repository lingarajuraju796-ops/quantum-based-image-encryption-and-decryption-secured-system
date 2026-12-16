# Quantum-Inspired Image Encryption

A Streamlit project that demonstrates passphrase-protected image exchange with a five-qubit discrete-time quantum-walk statevector simulation and AES-256-GCM authenticated encryption.

## Run locally

Open this repository in VS Code, open **Terminal → New Terminal**, and run:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app_statevector.py
```

Open the local URL printed by Streamlit, usually `http://localhost:8501`.

## Deploy on Streamlit Community Cloud

Create a Community Cloud app from this GitHub repository and choose:

- Branch: `main`
- Main file path: `app_statevector.py`

The root `requirements.txt` installs the dependencies, and `.streamlit/config.toml` sets the upload limit. Deploying this app means the server processes the uploaded image and passphrase. Use sample images for a public demo. For private material, run it locally on both computers.

## Algorithm

A NumPy statevector has 32 complex amplitudes for one coin qubit and four position qubits. The app simulates Hadamard and parameterized RY/RZ gates, plus coin-controlled shifts on a 16-position ring. It combines probability distributions from the final two steps so every ring position contributes to the reversible nibble mapping.

The mapping and a keyed XOR step are educational preprocessing. Scrypt derives separate keys from a random salt and passphrase; AES-256-GCM encrypts and authenticates the image file bytes. AES-GCM is the security layer. This project does not run on quantum hardware and the walk does not independently provide cryptographic security.

## File exchange

1. Choose an image in **Encrypt and send**, set a passphrase of at least 12 characters, and download the `.qimg` file.
2. Send the `.qimg` file as a document.
3. Send the passphrase through a separate channel.
4. The recipient opens this app, uploads the `.qimg` file in **Receive and decrypt**, and enters the passphrase.

The app writes QIMG version 4 files. The hosted demo is not end-to-end encrypted because the server handles the image and passphrase. This is a project prototype, not a professionally audited secure messaging service.

