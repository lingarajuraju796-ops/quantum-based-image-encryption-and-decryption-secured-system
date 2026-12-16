# Quantum-Inspired Image Encryption

A Streamlit mini project for encrypting and restoring images with a passphrase.

## How it works

`app_statevector.py` simulates a five-qubit discrete-time quantum walk as a NumPy statevector. The walk demonstrates qubit gates and produces a reversible byte mapping. AES-256-GCM encrypts the image package and detects changes or an incorrect passphrase.

This is a local classical simulation. It does not use Qiskit or a physical quantum computer. AES-GCM is the security layer; the walk is educational preprocessing.

## Run in VS Code

Open a terminal in this folder and run:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app_statevector.py
```

## Deploy on Streamlit Community Cloud

Create a Community Cloud app from this GitHub repository. Choose the `main` branch and `app_statevector.py` as the app file. Community Cloud installs the packages listed in `requirements.txt`.

## File compatibility and privacy

This app writes QIMG version 3 files. Decrypt a file with this same app version. When hosted, uploaded images and passphrases are processed by the server, so use sample images for public demonstrations.