import streamlit as st
import pandas as pd
import random
from phe import paillier

st.set_page_config(
    page_title="Homomorphic Encryption Lab",
    page_icon="🔐",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("🔐 Homomorphic Encryption Lab")
st.caption("An interactive educational demonstration of additive homomorphic encryption using the Paillier cryptosystem.")

st.info(
    "This application demonstrates **additive homomorphic encryption**. "
    "It supports addition of encrypted values and multiplication of an encrypted value by a plaintext integer. "
    "It is not a fully homomorphic encryption (FHE) implementation."
)

# ---------- Session state ----------
if "public_key" not in st.session_state:
    st.session_state.public_key = None
if "private_key" not in st.session_state:
    st.session_state.private_key = None
if "key_bits" not in st.session_state:
    st.session_state.key_bits = 1024

def generate_keys(bits: int):
    pub, priv = paillier.generate_paillier_keypair(n_length=bits)
    st.session_state.public_key = pub
    st.session_state.private_key = priv
    st.session_state.key_bits = bits

def require_keys():
    return st.session_state.public_key is not None and st.session_state.private_key is not None

def short_ciphertext(value, head=48, tail=24):
    value = str(value)
    if len(value) <= head + tail + 8:
        return value
    return f"{value[:head]} … {value[-tail:]}  ({len(value)} digits)"

# ---------- Sidebar ----------
with st.sidebar:
    st.header("Key management")
    st.write("Paillier uses a public key for encryption and a private key for decryption.")
    bits = st.selectbox("Key size (bits)", [512, 1024, 2048], index=1,
                        help="Larger keys are slower. These sizes are provided for classroom experimentation, not as a production security recommendation.")
    if st.button("Generate / regenerate key pair", type="primary", use_container_width=True):
        with st.spinner("Generating Paillier key pair..."):
            generate_keys(bits)
        st.success(f"New {bits}-bit key pair generated.")
    if require_keys():
        st.success(f"Key pair ready ({st.session_state.key_bits}-bit modulus).")
        st.metric("Public modulus n (digits)", len(str(st.session_state.public_key.n)))
        st.caption("The private key remains in this Streamlit session.")
    else:
        st.warning("Generate a key pair to begin.")
    if st.button("Clear session keys", use_container_width=True):
        st.session_state.public_key = None
        st.session_state.private_key = None
        st.rerun()

if not require_keys():
    st.warning("Generate a key pair from the sidebar to enable the demonstrations.")
    st.stop()

public_key = st.session_state.public_key
private_key = st.session_state.private_key

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Overview", "Encrypt & decrypt", "Homomorphic addition",
    "Scalar multiplication", "Mathematics & security"
])

with tab1:
    st.subheader("What is homomorphic encryption?")
    st.write(
        "Homomorphic encryption is a form of encryption that enables selected computations "
        "to be carried out on ciphertexts. The result, when decrypted, corresponds to the "
        "result of performing the supported operation on the original plaintext data."
    )
    c1, c2, c3 = st.columns(3)
    c1.metric("Cryptosystem", "Paillier")
    c2.metric("Supported operation", "Addition")
    c3.metric("Encryption type", "Probabilistic")
    st.markdown("#### Demonstration workflow")
    st.markdown("""
    1. Generate a public/private key pair.
    2. Encrypt input numbers with the public key.
    3. Perform an allowed operation on ciphertexts.
    4. Decrypt the resulting ciphertext with the private key.
    5. Compare the decrypted result with the expected plaintext result.
    """)
    st.markdown("#### Where can this idea be useful?")
    st.write(
        "Examples include privacy-preserving aggregation, encrypted statistical totals, "
        "and certain collaborative analytics settings where a computation service should "
        "not need to see the underlying values."
    )
    st.warning(
        "The demo is intentionally small and transparent. It does not provide a secure "
        "deployment, access control, network protocol, key storage, or protection against "
        "side channels and application-level data leakage."
    )

with tab2:
    st.subheader("Encrypt and decrypt individual values")
    left, right = st.columns(2)
    with left:
        value = st.number_input("Plaintext integer", min_value=-100000, max_value=100000,
                                value=42, step=1, key="single_plain")
        if st.button("Encrypt value", key="encrypt_one", type="primary"):
            st.session_state.single_cipher = public_key.encrypt(int(value))
            st.session_state.single_original = int(value)
    with right:
        st.markdown("**Encryption uses the public key.**")
        st.code("ciphertext = public_key.encrypt(plaintext)", language="python")
        st.markdown("**Decryption uses the private key.**")
        st.code("plaintext = private_key.decrypt(ciphertext)", language="python")

    if "single_cipher" in st.session_state:
        cipher = st.session_state.single_cipher
        decrypted = private_key.decrypt(cipher)
        st.success("Value encrypted and decrypted successfully.")
        a, b = st.columns(2)
        a.metric("Original plaintext", st.session_state.single_original)
        b.metric("Decrypted plaintext", decrypted)
        st.write("Encrypted representation (truncated):")
        st.code(short_ciphertext(cipher.ciphertext()), language="text")
        st.caption("The displayed ciphertext is abbreviated for readability; it is not the original plaintext.")

with tab3:
    st.subheader("Homomorphic addition")
    st.write("Paillier supports addition of encrypted values. The encrypted values can be combined before decryption.")
    col1, col2 = st.columns(2)
    with col1:
        a = st.number_input("Plaintext A", min_value=-100000, max_value=100000, value=15, step=1, key="add_a")
    with col2:
        b = st.number_input("Plaintext B", min_value=-100000, max_value=100000, value=27, step=1, key="add_b")
    if st.button("Encrypt and add ciphertexts", key="do_add", type="primary"):
        ca = public_key.encrypt(int(a))
        cb = public_key.encrypt(int(b))
        csum = ca + cb
        st.session_state.add_demo = {
            "a": int(a), "b": int(b), "ca": ca, "cb": cb, "csum": csum
        }
    if "add_demo" in st.session_state:
        d = st.session_state.add_demo
        expected = d["a"] + d["b"]
        decrypted = private_key.decrypt(d["csum"])
        st.markdown("#### Encrypted computation")
        st.code("Enc(A) + Enc(B)  →  Enc(A + B)", language="text")
        t1, t2, t3 = st.columns(3)
        t1.metric("Plaintext A", d["a"])
        t2.metric("Plaintext B", d["b"])
        t3.metric("Expected sum", expected)
        st.write("Ciphertext A (truncated):")
        st.code(short_ciphertext(d["ca"].ciphertext()), language="text")
        st.write("Ciphertext B (truncated):")
        st.code(short_ciphertext(d["cb"].ciphertext()), language="text")
        st.write("Combined ciphertext (truncated):")
        st.code(short_ciphertext(d["csum"].ciphertext()), language="text")
        st.metric("Decrypted encrypted sum", decrypted)
        if decrypted == expected:
            st.success("Verification passed: decrypt(Enc(A) + Enc(B)) = A + B.")
        else:
            st.error("Verification failed.")

    st.divider()
    st.markdown("#### Aggregate a list of values")
    values_text = st.text_input("Comma-separated integers", value="12, 25, 8, 40, 15", key="aggregate_values")
    if st.button("Compute encrypted aggregate", key="aggregate_button"):
        try:
            values = [int(x.strip()) for x in values_text.split(",") if x.strip()]
            if not values:
                raise ValueError("Enter at least one integer.")
            if len(values) > 30:
                raise ValueError("For this demonstration, enter no more than 30 values.")
            encrypted_values = [public_key.encrypt(v) for v in values]
            encrypted_total = encrypted_values[0]
            for item in encrypted_values[1:]:
                encrypted_total = encrypted_total + item
            st.session_state.aggregate_demo = {
                "values": values, "encrypted_total": encrypted_total
            }
        except ValueError as exc:
            st.error(f"Input error: {exc}")
    if "aggregate_demo" in st.session_state:
        agg = st.session_state.aggregate_demo
        total = private_key.decrypt(agg["encrypted_total"])
        st.dataframe(pd.DataFrame({"Input value": agg["values"]}), use_container_width=True, hide_index=True)
        x, y = st.columns(2)
        x.metric("Plaintext sum (for verification)", sum(agg["values"]))
        y.metric("Decrypted encrypted aggregate", total)
        st.success("Aggregate verified." if total == sum(agg["values"]) else "Aggregate mismatch.")

with tab4:
    st.subheader("Homomorphic scalar multiplication")
    st.write(
        "Paillier also allows an encrypted value to be multiplied by a known plaintext integer. "
        "The multiplier is not encrypted in this operation."
    )
    x, y = st.columns(2)
    with x:
        plain = st.number_input("Plaintext value", min_value=-100000, max_value=100000,
                                value=18, step=1, key="scalar_plain")
    with y:
        scalar = st.number_input("Plaintext integer multiplier", min_value=0, max_value=1000,
                                 value=4, step=1, key="scalar_factor")
    if st.button("Encrypt and multiply", key="scalar_button", type="primary"):
        encrypted = public_key.encrypt(int(plain))
        product_cipher = encrypted * int(scalar)
        st.session_state.scalar_demo = {
            "plain": int(plain), "scalar": int(scalar),
            "encrypted": encrypted, "product_cipher": product_cipher
        }
    if "scalar_demo" in st.session_state:
        d = st.session_state.scalar_demo
        result = private_key.decrypt(d["product_cipher"])
        expected = d["plain"] * d["scalar"]
        st.code("k × Enc(A)  →  Enc(k × A)", language="text")
        q1, q2, q3 = st.columns(3)
        q1.metric("Plaintext A", d["plain"])
        q2.metric("Multiplier k", d["scalar"])
        q3.metric("Expected product", expected)
        st.write("Encrypted product (truncated):")
        st.code(short_ciphertext(d["product_cipher"].ciphertext()), language="text")
        st.metric("Decrypted encrypted product", result)
        st.success("Verification passed." if result == expected else "Verification failed.")

with tab5:
    st.subheader("Mathematical idea behind Paillier")
    st.markdown("""
    Let the public key contain an RSA-like modulus \\(n=pq\\), where \\(p\\) and \\(q\\)
    are secret primes. The message space is represented modulo \\(n\\), and ciphertexts
    are elements modulo \\(n^2\\).

    A simplified description of encryption is:

    \\[
    E(m,r)=g^m r^n \\bmod n^2
    \\]

    where \\(m\\) is the plaintext, \\(r\\) is fresh random input, and \\(g\\) is a
    public parameter. Fresh randomness makes encryption probabilistic: encrypting the
    same plaintext twice normally produces different ciphertexts.

    The additive homomorphic property is:

    \\[
    D(E(m_1,r_1)\\cdot E(m_2,r_2)\\bmod n^2)
    =m_1+m_2\\pmod n
    \\]

    Scalar multiplication by a known integer \\(k\\) is supported through ciphertext
    exponentiation (or the corresponding library operation):

    \\[
    D(E(m,r)^k\\bmod n^2)=k m\\pmod n
    \\]
    """)
    st.markdown("#### What Paillier does not provide")
    st.markdown("""
    - It does not directly provide multiplication of two encrypted values.
    - It is not fully homomorphic encryption.
    - It does not by itself provide comparisons, branching, or arbitrary program execution over ciphertexts.
    - It does not remove the need for secure key management and careful system design.
    """)
    st.markdown("#### Security and responsible use")
    st.warning(
        "Use this application only for learning and experimentation. Do not enter confidential, "
        "personal, financial, health, or business data. Do not use the demo keys or this application "
        "as a production cryptographic system. Production deployments require expert cryptographic "
        "review, appropriate parameter choices, secure key custody, threat modelling, and protection "
        "against implementation and operational attacks."
    )
    st.caption("Implementation: Python phe (python-paillier). Arithmetic is demonstrated with integers.")

st.divider()
st.caption("Homomorphic Encryption Lab | Educational demonstration | Paillier additive homomorphic encryption")
