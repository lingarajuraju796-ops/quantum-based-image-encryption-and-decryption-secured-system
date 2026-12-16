"""Quantum-Inspired Image Encryption: a Streamlit project demonstration."""

from __future__ import annotations

import base64
import hashlib
import html
import io
import secrets
import warnings

import numpy as np
import streamlit as st
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
from PIL import Image, UnidentifiedImageError


APP_TITLE = "Quantum-Inspired Image Encryption"
MAGIC = b"QIMG"
VERSION = b"\x04"
SALT_SIZE = 16
NONCE_SIZE = 12
HEADER_SIZE = len(MAGIC) + len(VERSION) + SALT_SIZE + NONCE_SIZE
TAG_SIZE = 16
MAX_UPLOAD_MB = 20
MAX_IMAGE_PIXELS = 40_000_000
ALLOWED_IMAGE_TYPES = ["png", "jpg", "jpeg", "webp", "bmp", "gif"]

st.set_page_config(
    page_title=APP_TITLE,
    page_icon="🔐",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');
      :root { --ink:#edf5ff; --muted:#a4b2c8; --line:rgba(151,180,224,.16); --cyan:#6ce7dc; --blue:#7b9dff; }
      html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
      .stApp { background:radial-gradient(ellipse at 12% 0%,rgba(38,72,139,.28),transparent 36%),
        radial-gradient(ellipse at 90% 12%,rgba(35,145,160,.15),transparent 30%),#080e19; color:var(--ink); }
      [data-testid="stHeader"] { background:rgba(8,14,25,.78); }
      [data-testid="stToolbar"] { right:1rem; }
      .block-container { max-width:1240px; padding-top:1.5rem; padding-bottom:3rem; }
      h1,h2,h3,h4 { font-family:'Manrope',sans-serif !important; color:var(--ink) !important; }
      p, label, [data-testid="stMarkdownContainer"] { color:var(--ink); }
      .hero { position:relative; overflow:hidden; padding:2rem 2.2rem; border:1px solid rgba(142,177,230,.2); border-radius:22px;
        background:linear-gradient(115deg,rgba(17,31,53,.98),rgba(12,28,43,.96));
        box-shadow:0 18px 48px rgba(0,0,0,.2),inset 0 1px rgba(255,255,255,.04); }
      .hero:before { content:''; position:absolute; right:0; top:22%; width:3px; height:56%;
        background:linear-gradient(180deg,transparent,#6ce7dc,transparent); opacity:.8; }
      .hero-content { max-width:900px; }
      .hero-title { margin:0 0 .7rem; font:800 clamp(2rem,4vw,3rem)/1.1 'Manrope',sans-serif; letter-spacing:-.04em; color:#f4f8ff; }
      .hero-copy { max-width:820px; margin:0; color:#aab8ce; font-size:1rem; line-height:1.65; }
      .section-heading { display:flex; justify-content:space-between; align-items:end; gap:1rem; margin:1.65rem .15rem .8rem; }
      .section-title { color:#f1f6ff; font:750 1.08rem 'Manrope',sans-serif; }
      .section-caption { color:#8292aa; font-size:.78rem; }
      .step-grid { display:grid; grid-template-columns:repeat(3,1fr); gap:.85rem; }
      .step-card { position:relative; overflow:hidden; border:1px solid var(--line); border-radius:17px;
        background:linear-gradient(145deg,rgba(18,31,52,.9),rgba(12,22,38,.92)); padding:1rem 1.1rem 1.05rem; min-height:125px; }
      .step-card:after { content:''; position:absolute; width:110px; height:110px; right:-60px; top:-60px; border-radius:50%;
        background:rgba(102,143,255,.11); filter:blur(4px); }
      .step-top { display:flex; justify-content:flex-start; align-items:center; }
      .step-number { color:#8eece2; font-size:.68rem; font-weight:700; letter-spacing:.13em; }
      .step-title { color:#edf4ff; font-weight:700; margin:.48rem 0 .3rem; }
      .step-copy { color:#95a5bd; font-size:.82rem; line-height:1.45; }
      .notice { border:1px solid rgba(123,157,255,.25); border-left:4px solid #7b9dff; border-radius:12px; padding:.9rem 1rem;
        background:rgba(26,42,70,.55); color:#c3d0e4; font-size:.9rem; line-height:1.5; }
      .success-panel { border:1px solid rgba(85,218,178,.33); background:rgba(15,63,56,.43); border-radius:16px;
        padding:1rem 1.1rem; color:#a8f1d8; }
      .muted { color:#9cabc1; font-size:.88rem; }
      div[data-testid="stTabs"] [role="tablist"] { gap:.5rem; border-bottom:1px solid rgba(151,180,224,.13); }
      div[data-testid="stTabs"] button[role="tab"] { border-radius:10px 10px 0 0; color:#aab8ce; font-weight:650; }
      div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] { color:#8df0e5; border-bottom-color:#6ce7dc; }
      div.stButton > button, div.stDownloadButton > button { border-radius:11px; font-weight:700; min-height:2.75rem;
        border:1px solid rgba(155,181,226,.24); background:#15243c; color:#edf5ff; transition:transform .18s ease,box-shadow .18s ease; }
      div.stButton > button:hover, div.stDownloadButton > button:hover { border-color:rgba(108,231,220,.65); color:#fff; transform:translateY(-1px); box-shadow:0 8px 22px rgba(28,164,159,.13); }
      div.stButton > button[kind="primary"] { background:linear-gradient(100deg,#56d5ca,#8bded6); border-color:#6ce7dc; color:#071720; }
      div[data-testid="stFileUploader"] section { border:1px dashed rgba(141,170,221,.38); border-radius:15px;
        background:rgba(14,25,42,.7); color:#d6e2f3; }
      div[data-testid="stFileUploader"] small, div[data-testid="stFileUploader"] span { color:#a9b8ce; }
      [data-baseweb="input"] input, [data-baseweb="textarea"] textarea { background:#0d1829 !important; color:#eff6ff !important;
        border-color:rgba(151,180,224,.25) !important; }
      [data-baseweb="input"] input::placeholder { color:#73839b !important; }
      [data-testid="stExpander"] { border:1px solid rgba(151,180,224,.16); border-radius:14px; background:rgba(14,24,40,.55); }
      [data-testid="stExpander"] summary { color:#dce7f7; }
      [data-testid="stImage"] img { border:1px solid rgba(151,180,224,.18); border-radius:15px; }
      .footer-note { color:#6f819c; font-size:.76rem; text-align:center; padding-top:1.7rem; }
      @media (max-width:760px) {
        .hero { padding:1.45rem; }
        .step-grid { grid-template-columns:1fr; }
        .section-heading { align-items:start; flex-direction:column; gap:.2rem; }
      }
    </style>
    """,
    unsafe_allow_html=True,
)


def clear_encryption_state() -> None:
    """Discard a previous encrypted result when a different source image is selected."""
    for key in ("encrypted_package", "encrypted_download_name"):
        st.session_state.pop(key, None)


def clear_decryption_state() -> None:
    """Hide a previously decrypted image when the selected package changes."""
    for key in ("decrypted_image", "decrypted_download_name", "decrypted_image_format"):
        st.session_state.pop(key, None)


def derive_keys(passphrase: str, salt: bytes) -> tuple[bytes, bytes]:
    """Derive independent AES and educational XOR-preprocessing keys with scrypt."""
    key_material = Scrypt(salt=salt, length=64, n=2**14, r=8, p=5).derive(
        passphrase.encode("utf-8")
    )
    return key_material[:32], key_material[32:]


def xor_mask(data: bytes, mix_key: bytes) -> bytes:
    """Apply a reversible keyed XOR stream; AES-GCM remains the security layer."""
    output = bytearray(len(data))
    offset = 0
    counter = 0
    while offset < len(data):
        block = hashlib.blake2s(
            counter.to_bytes(8, "big"), key=mix_key, digest_size=32
        ).digest()
        count = min(len(block), len(data) - offset)
        for index in range(count):
            output[offset + index] = data[offset + index] ^ block[index]
        offset += count
        counter += 1
    return bytes(output)


def _simulate_walk_probabilities(walk_key: bytes, branch: bytes) -> np.ndarray:
    """Evolve a five-qubit coined walk as a 32-amplitude NumPy statevector."""
    branch_key = hashlib.blake2s(branch, key=walk_key, digest_size=32).digest()
    parameter_bytes = hashlib.blake2s(
        b"QIMG-STATEVECTOR-DTQW-parameters", key=branch_key, digest_size=32
    ).digest()

    def fraction(start: int) -> float:
        value = int.from_bytes(parameter_bytes[start : start + 8], "big")
        return value / float(2**64)

    position_start = parameter_bytes[0] & 0x0F
    coin_angle = 0.35 + fraction(8) * 1.3
    coin_phase = 2 * np.pi * fraction(16)
    amplitudes = np.zeros(32, dtype=np.complex128)
    amplitudes[position_start << 1] = 1.0

    # Qubit 0 is the coin; qubits 1-4 encode the 16-position ring.
    # Apply H to the coin qubit.
    inverse_sqrt_two = 1 / np.sqrt(2)
    for basis in range(0, 32, 2):
        zero, one = amplitudes[basis], amplitudes[basis + 1]
        amplitudes[basis] = (zero + one) * inverse_sqrt_two
        amplitudes[basis + 1] = (zero - one) * inverse_sqrt_two

    cosine = np.cos(coin_angle / 2)
    sine = np.sin(coin_angle / 2)
    phase_zero = np.exp(-0.5j * coin_phase)
    phase_one = np.exp(0.5j * coin_phase)

    total_probabilities = np.zeros(32, dtype=np.float64)
    for step in range(24):
        # Apply RY then RZ to the coin qubit, as in the circuit version.
        for basis in range(0, 32, 2):
            zero, one = amplitudes[basis], amplitudes[basis + 1]
            amplitudes[basis] = cosine * zero - sine * one
            amplitudes[basis + 1] = sine * zero + cosine * one
            amplitudes[basis] *= phase_zero
            amplitudes[basis + 1] *= phase_one

        # Coin=1 moves right; coin=0 moves left on the ring.
        shifted = np.zeros_like(amplitudes)
        for position in range(16):
            for coin in range(2):
                next_position = (position + (1 if coin else -1)) & 0x0F
                shifted[(next_position << 1) | coin] = amplitudes[
                    (position << 1) | coin
                ]
        amplitudes = shifted
        # Adjacent final steps cover both ring parities. A single even-length
        # walk only reaches 8 of the 16 positions from a given start state.
        if step >= 22:
            total_probabilities += np.abs(amplitudes) ** 2

    probabilities = np.zeros(16, dtype=np.float64)
    for position in range(16):
        probabilities[position] = (
            total_probabilities[position << 1]
            + total_probabilities[(position << 1) | 1]
        )
    return probabilities / probabilities.sum()


def _walk_nibble_permutation(walk_key: bytes, branch: bytes) -> np.ndarray:
    """Rank one measured-position distribution into a reversible nibble map."""
    branch_key = hashlib.blake2s(branch, key=walk_key, digest_size=32).digest()
    probabilities = _simulate_walk_probabilities(walk_key, branch)
    tie_breakers = [
        hashlib.blake2s(bytes([value]), key=branch_key, digest_size=8).digest()
        for value in range(16)
    ]
    ordering = sorted(
        range(16),
        key=lambda value: (
            int(round(float(probabilities[value]) * 10**12)),
            tie_breakers[value],
        ),
    )
    permutation = np.empty(16, dtype=np.uint8)
    for rank, input_value in enumerate(ordering):
        permutation[input_value] = rank
    return permutation


def build_qiw_sbox(walk_key: bytes) -> np.ndarray:
    """Build a reversible byte permutation from two keyed five-qubit walks."""
    high_nibble = _walk_nibble_permutation(walk_key, b"high-nibble")
    low_nibble = _walk_nibble_permutation(walk_key, b"low-nibble")
    sbox = np.empty(256, dtype=np.uint8)
    for value in range(256):
        high = int(high_nibble[value >> 4])
        low = int(low_nibble[value & 0x0F])
        sbox[value] = (high << 4) | low
    return sbox


def substitute_bytes(data: bytes, substitution_box: np.ndarray) -> bytes:
    """Apply a reversible 256-entry byte substitution table."""
    values = np.frombuffer(data, dtype=np.uint8)
    return substitution_box[values].tobytes()


def encrypt_image(image_bytes: bytes, passphrase: str) -> bytes:
    """Return a versioned QIMG envelope containing authenticated ciphertext."""
    salt = secrets.token_bytes(SALT_SIZE)
    nonce = secrets.token_bytes(NONCE_SIZE)
    header = MAGIC + VERSION + salt + nonce
    aes_key, mix_key = derive_keys(passphrase, salt)
    walk_sbox = build_qiw_sbox(mix_key)
    substituted_bytes = substitute_bytes(image_bytes, walk_sbox)
    mixed_bytes = xor_mask(substituted_bytes, mix_key)
    ciphertext = AESGCM(aes_key).encrypt(nonce, mixed_bytes, header)
    return header + ciphertext


def decrypt_image(package: bytes, passphrase: str) -> bytes:
    """Authenticate and decrypt a QIMG envelope, raising InvalidTag on failure."""
    if len(package) < HEADER_SIZE + TAG_SIZE:
        raise ValueError("This file is too short to be a valid QIMG package.")
    if package[: len(MAGIC)] != MAGIC:
        raise ValueError("This file is not a QIMG encrypted image.")
    if package[len(MAGIC) : len(MAGIC) + 1] != VERSION:
        raise ValueError("This QIMG version is not supported by this app.")

    salt_start = len(MAGIC) + len(VERSION)
    salt = package[salt_start : salt_start + SALT_SIZE]
    nonce_start = salt_start + SALT_SIZE
    nonce = package[nonce_start : nonce_start + NONCE_SIZE]
    header = package[:HEADER_SIZE]
    ciphertext = package[HEADER_SIZE:]
    aes_key, mix_key = derive_keys(passphrase, salt)
    mixed_bytes = AESGCM(aes_key).decrypt(nonce, ciphertext, header)
    substituted_bytes = xor_mask(mixed_bytes, mix_key)
    walk_sbox = build_qiw_sbox(mix_key)
    inverse_sbox = np.empty(256, dtype=np.uint8)
    inverse_sbox[walk_sbox] = np.arange(256, dtype=np.uint8)
    return substitute_bytes(substituted_bytes, inverse_sbox)


def inspect_image(image_bytes: bytes) -> tuple[str, int, int]:
    """Validate image data and return its format and dimensions."""
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(image_bytes)) as image:
                image_format = (image.format or "PNG").upper()
                width, height = image.size
                image.verify()
    except (Image.DecompressionBombError, Image.DecompressionBombWarning) as exc:
        raise ValueError(
            f"The image is too large to inspect safely (maximum {MAX_IMAGE_PIXELS:,} pixels)."
        ) from exc
    except (UnidentifiedImageError, OSError) as exc:
        raise ValueError("The selected file is not a supported, readable image.") from exc
    if width * height > MAX_IMAGE_PIXELS:
        raise ValueError(
            f"The image is too large to inspect safely (maximum {MAX_IMAGE_PIXELS:,} pixels)."
        )
    return image_format, width, height


def animation_panel(image_bytes: bytes, image_format: str, mode: str) -> None:
    """Render the image transition in an isolated HTML component."""
    mime = Image.MIME.get(image_format.upper(), "image/png")
    encoded = base64.b64encode(image_bytes).decode("ascii")
    if mode == "vanish":
        animation = "vanish 2.2s cubic-bezier(.55,.02,.8,.35) forwards"
        label = "Securing image…"
        keyframes = """
          @keyframes vanish {
            0% { opacity:1; filter:blur(0) saturate(1); transform:scale(1); }
            35% { opacity:.9; filter:blur(2px) saturate(1.4); transform:scale(.99); }
            72% { opacity:.42; filter:blur(8px) saturate(1.8); transform:scale(.96); }
            100% { opacity:0; filter:blur(18px) saturate(2); transform:scale(.92); }
          }
        """
    else:
        animation = "reveal 1.6s cubic-bezier(.18,.75,.25,1) both"
        label = "Image restored"
        keyframes = """
          @keyframes reveal {
            0% { opacity:0; filter:blur(16px); transform:scale(.94); }
            65% { opacity:.85; filter:blur(2px); transform:scale(1.01); }
            100% { opacity:1; filter:blur(0); transform:scale(1); }
          }
        """

    st.components.v1.html(
        f"""
        <!doctype html><html><head><meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
          * {{ box-sizing:border-box; }}
          body {{ margin:0; padding:10px; background:transparent; font-family:Arial,sans-serif; }}
          .stage {{ min-height:280px; display:flex; align-items:center; justify-content:center; flex-direction:column; gap:12px; }}
          img {{ display:block; max-width:100%; max-height:300px; object-fit:contain; border-radius:14px;
            box-shadow:0 12px 34px rgba(20,35,60,.15); animation:{animation}; }}
          .label {{ color:#53627a; font-size:13px; font-weight:600; letter-spacing:.02em; }}
          {keyframes}
        </style></head><body><div class="stage">
          <img src="data:{html.escape(mime, quote=True)};base64,{encoded}" alt="Image transition">
          <div class="label">{label}</div>
        </div></body></html>
        """,
        height=350,
        scrolling=False,
    )


def render_header() -> None:
    st.markdown(
        """
        <section class="hero">
          <div class="hero-content">
            <div class="hero-title">Quantum-Inspired Image Encryption</div>
            <p class="hero-copy">Encrypt and restore images with a passphrase. A five-qubit statevector walk demonstrates quantum gates; AES-GCM encrypts the file and detects tampering.</p>
          </div>
        </section>
        <div class="section-heading">
          <div class="section-title">How it works</div>
          <div class="section-caption">Select an image, encrypt it, then restore it with the passphrase.</div>
        </div>
        <div class="step-grid">
          <div class="step-card"><div class="step-top"><span class="step-number">01 / SELECT</span></div>
            <div class="step-title">Choose an image</div><div class="step-copy">Start with a PNG, JPG, WEBP, BMP, or GIF from your device.</div></div>
          <div class="step-card"><div class="step-top"><span class="step-number">02 / ENCRYPT</span></div>
            <div class="step-title">Create a secure package</div><div class="step-copy">Set a passphrase and download the protected <code>.qimg</code> file.</div></div>
          <div class="step-card"><div class="step-top"><span class="step-number">03 / RESTORE</span></div>
            <div class="step-title">Decrypt and verify</div><div class="step-copy">Use the same app and passphrase to restore the image and check its integrity.</div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_algorithm_overview() -> None:
    with st.expander("Algorithm and security design", expanded=False):
        st.markdown(
            """
            **1. Passphrase key derivation - scrypt**  
            A random salt and the passphrase derive two separate 256-bit keys.

            **2. Five-qubit statevector walk**  
            A 32-amplitude complex statevector represents one coin qubit and four
            position qubits. Hadamard and parameterized RY/RZ gates act on the coin;
            coin-controlled cyclic shifts move the position across 16 states. The
            probabilities from the final two steps of two keyed walks are combined
            to cover all 16 ring positions; they define reversible high- and
            low-nibble permutations. Values are quantized before sorting to reduce
            cross-platform floating-point ordering differences.

            **3. Reversible preprocessing - substitution and XOR**  
            The table substitutes each byte, then a keyed XOR stream mixes the result.
            Both steps can be reversed with the derived key material.

            **4. Authenticated encryption - AES-256-GCM**  
            AES-GCM encrypts the transformed bytes and authenticates the package.
            A wrong passphrase or modified package fails authentication.

            **Scope**  
            This version simulates qubit amplitudes and gates in NumPy; it does not
            use Qiskit or a physical quantum processor. The walk is educational
            preprocessing, not a security primitive. AES-GCM provides authenticated
            encryption and is the security layer. This version writes QIMG format
            version 4 files. Earlier QIMG versions use different preprocessing and
            are not accepted by this app.
            """
        )


def render_encrypt_tab() -> None:
    st.subheader("Encrypt and send")
    st.markdown(
        '<p class="muted">Create a password-protected <code>.qimg</code> file. Share the passphrase with the recipient through a separate channel.</p>',
        unsafe_allow_html=True,
    )
    uploaded = st.file_uploader(
        "Choose an image",
        type=ALLOWED_IMAGE_TYPES,
        help=f"Supported formats: PNG, JPG, WEBP, BMP, and GIF. Maximum size: {MAX_UPLOAD_MB} MB.",
        key="encrypt_upload",
        on_change=clear_encryption_state,
    )

    if uploaded is None:
        st.info("Select an image to begin.")
        return

    if uploaded.size > MAX_UPLOAD_MB * 1024 * 1024:
        st.error(f"The image exceeds the {MAX_UPLOAD_MB} MB upload limit.")
        return

    image_bytes = uploaded.getvalue()
    try:
        image_format, width, height = inspect_image(image_bytes)
    except ValueError as exc:
        st.error(str(exc))
        return

    is_encrypted = "encrypted_package" in st.session_state
    if is_encrypted:
        animation_panel(image_bytes, image_format, "vanish")
        st.markdown(
            '<div class="success-panel"><strong>Image encrypted.</strong> The original preview has been hidden. Download the .qimg file and send it to the recipient.</div>',
            unsafe_allow_html=True,
        )
        st.download_button(
            "Download encrypted image",
            data=st.session_state["encrypted_package"],
            file_name=st.session_state["encrypted_download_name"],
            mime="application/octet-stream",
            type="primary",
            use_container_width=True,
            key="download_encrypted",
        )
        st.caption("Send the passphrase separately. The .qimg attachment cannot be previewed as a normal image in WhatsApp.")
        return

    left, right = st.columns([1.15, 0.85], gap="large")
    with left:
        st.image(image_bytes, caption=f"{width} × {height} pixels · {image_format}", use_container_width=True)
    with right:
        st.markdown("#### Set a passphrase")
        passphrase = st.text_input(
            "Passphrase",
            type="password",
            key="encrypt_passphrase",
            help="Use at least 12 characters. Share it separately from the encrypted file.",
        )
        confirm = st.text_input("Confirm passphrase", type="password", key="encrypt_confirm")
        st.markdown(
            '<div class="notice">The passphrase is not included in the .qimg file. The app processes the image and passphrase on the machine running Streamlit; use non-sensitive sample images with a hosted demo.</div>',
            unsafe_allow_html=True,
        )
        st.write("")
        if st.button("Encrypt image", type="primary", use_container_width=True, key="encrypt_button"):
            if len(passphrase) < 12:
                st.error("Use a passphrase with at least 12 characters.")
            elif passphrase != confirm:
                st.error("The passphrases do not match.")
            else:
                try:
                    package = encrypt_image(image_bytes, passphrase)
                    st.session_state["encrypted_package"] = package
                    st.session_state["encrypted_download_name"] = (
                        f"encrypted_{secrets.token_hex(6)}.qimg"
                    )
                    st.rerun()
                except Exception as exc:
                    st.error(f"Encryption could not be completed: {exc}")


def render_decrypt_tab() -> None:
    st.subheader("Receive and decrypt")
    st.markdown(
        '<p class="muted">Upload a <code>.qimg</code> attachment and enter the passphrase to restore the image.</p>',
        unsafe_allow_html=True,
    )
    uploaded = st.file_uploader(
        "Choose an encrypted .qimg file",
        type=["qimg"],
        help="The sender can share this file as a document through WhatsApp or another file-sharing service.",
        key="decrypt_upload",
        on_change=clear_decryption_state,
    )
    if uploaded is None:
        st.info("Select a .qimg file to begin.")
        return

    passphrase = st.text_input("Passphrase", type="password", key="decrypt_passphrase")
    if st.button("Decrypt image", type="primary", key="decrypt_button"):
        clear_decryption_state()
        if not passphrase:
            st.error("Enter the passphrase for this file.")
        else:
            try:
                image_bytes = decrypt_image(uploaded.getvalue(), passphrase)
                image_format, width, height = inspect_image(image_bytes)
                st.session_state["decrypted_image"] = image_bytes
                st.session_state["decrypted_image_format"] = image_format
                st.session_state["decrypted_download_name"] = (
                    f"restored_{secrets.token_hex(6)}.{image_format.lower()}"
                )
                st.rerun()
            except InvalidTag:
                st.error("The passphrase is incorrect, or the encrypted file has been changed or damaged.")
            except ValueError as exc:
                st.error(str(exc))
            except Exception as exc:
                st.error(f"Decryption could not be completed: {exc}")

    if "decrypted_image" in st.session_state:
        restored = st.session_state["decrypted_image"]
        image_format = st.session_state["decrypted_image_format"]
        try:
            _, width, height = inspect_image(restored)
        except ValueError as exc:
            clear_decryption_state()
            st.error(str(exc))
            return
        animation_panel(restored, image_format, "reveal")
        st.markdown(
            '<div class="success-panel"><strong>Passphrase accepted.</strong> The authenticated image has been restored.</div>',
            unsafe_allow_html=True,
        )
        st.caption(f"{width} × {height} pixels · {image_format}")
        st.download_button(
            "Download restored image",
            data=restored,
            file_name=st.session_state["decrypted_download_name"],
            mime=Image.MIME.get(image_format.upper(), "application/octet-stream"),
            use_container_width=True,
            key="download_decrypted",
        )


render_header()
render_algorithm_overview()
st.write("")
encrypt_tab, decrypt_tab = st.tabs(["Encrypt and send", "Receive and decrypt"])
with encrypt_tab:
    render_encrypt_tab()
with decrypt_tab:
    render_decrypt_tab()

st.markdown(
    '<div class="footer-note">Educational prototype | Five-qubit NumPy statevector simulation | No Qiskit or quantum hardware is used | AES-GCM provides authenticated encryption</div>',
    unsafe_allow_html=True,
)

