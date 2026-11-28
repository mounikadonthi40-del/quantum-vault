import os
import streamlit as st
from kyber_py.ml_kem import ML_KEM_768
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

st.set_page_config(page_title="Quantum-Safe Data Vault", page_icon="🔐")
st.title("🔐 Quantum-Safe Data Vault")
st.caption("Protects future generations' files using NIST FIPS 203 (ML-KEM-768)")

# Step 1: Create Quantum-Safe Keys
if "ek" not in st.session_state:
    st.session_state.ek, st.session_state.dk = ML_KEM_768.keygen()

if st.button("🔄 Generate New Quantum Keys"):
    st.session_state.ek, st.session_state.dk = ML_KEM_768.keygen()
    st.success("New Quantum-Safe Public & Secret Keys created!")

col1, col2 = st.columns(2)
col1.metric("Old Lock (RSA-2048)", "Vulnerable", "Quantum Risk", delta_color="inverse")
col2.metric("Your Lock (ML-KEM-768)", "Quantum-Safe", "NIST FIPS 203")

# Step 2: Lock a File
st.subheader("1. Lock a File")
up_file = st.file_uploader("Upload any file (PDF, photo, text)")
if up_file and st.button("🔒 Lock File"):
    shared_key, ct = ML_KEM_768.encaps(st.session_state.ek)
    nonce = os.urandom(12)
    encrypted_data = AESGCM(shared_key).encrypt(nonce, up_file.read(), None)
    vault_bytes = len(ct).to_bytes(2, "big") + ct + nonce + encrypted_data

    st.success(f"Locked '{up_file.name}' safely!")
    st.download_button("⬇️ Download Locked File (.qvault)", vault_bytes, f"{up_file.name}.qvault")

# Step 3: Unlock a File
st.subheader("2. Unlock a File")
locked_file = st.file_uploader("Upload your .qvault file", type=["qvault"])
if locked_file and st.button("🔓 Unlock File"):
    try:
        data = locked_file.read()
        ct_len = int.from_bytes(data[:2], "big")
        ct, nonce, aes_ct = data[2:2+ct_len], data[2+ct_len:14+ct_len], data[14+ct_len:]

        shared_key = ML_KEM_768.decaps(st.session_state.dk, ct)
        original = AESGCM(shared_key).decrypt(nonce, aes_ct, None)
        orig_name = locked_file.name.replace(".qvault", "")

        st.success("File unlocked successfully!")
        st.download_button("⬇️ Download Original File", original, orig_name)
    except Exception:
        st.error("Wrong key or damaged file!")
      
