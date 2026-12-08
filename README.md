# Homomorphic Encryption Lab — Streamlit Demo

An interactive educational application demonstrating **additive homomorphic encryption** using the **Paillier cryptosystem** and the Python `phe` library.

## Features

- Generate Paillier public/private key pairs (512, 1024, or 2048-bit modulus options).
- Encrypt and decrypt signed integer values.
- Add encrypted values without decrypting them first.
- Aggregate a list of encrypted integers.
- Multiply an encrypted value by a known plaintext integer.
- Verify decrypted encrypted-computation results against ordinary plaintext calculations.
- Inspect abbreviated ciphertext representations.
- Explore the mathematical basis, capabilities, limitations, and security considerations of Paillier encryption.

## Important scope clarification

This is an **additive homomorphic encryption** demonstration, not a fully homomorphic encryption (FHE) implementation. Paillier supports addition of encrypted values and multiplication of an encrypted value by a plaintext integer. It does not directly support multiplication of two encrypted values or arbitrary computation over ciphertexts.

## Installation

Python 3.9 or later is recommended.

```bash
git clone https://github.com/<your-username>/<repository-name>.git
cd <repository-name>
python -m venv .venv
```

Activate the virtual environment:

**Windows**
```bash
.venv\Scripts\activate
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the application

```bash
streamlit run app.py
```

Streamlit will display a local URL, usually `http://localhost:8501`.

## How to use

1. Open the **Key management** panel in the sidebar.
2. Select a key size and generate a key pair.
3. Use **Encrypt & decrypt** to encrypt an integer and confirm that it decrypts to the original value.
4. Use **Homomorphic addition** to encrypt two values, add the ciphertexts, and decrypt the combined ciphertext.
5. Use the aggregation control to add a list of encrypted integers.
6. Use **Scalar multiplication** to multiply an encrypted value by a plaintext integer.
7. Explore **Mathematics & security** for the underlying equations and limitations.

## Core Paillier properties

For plaintexts \(m_1\) and \(m_2\), Paillier provides:

\[
D(E(m_1)\cdot E(m_2)) = m_1+m_2 \pmod n
\]

For a known plaintext integer \(k\):

\[
D(E(m)^k) = km \pmod n
\]

The library exposes these operations through encrypted-number arithmetic. Encryption is probabilistic, so encrypting the same plaintext more than once normally produces different ciphertexts.

## Project structure

```text
homomorphic-encryption-lab/
├── app.py
├── requirements.txt
└── README.md
```

## Educational use cases

- Cryptography and information-security courses
- Privacy-preserving data analytics workshops
- Introduction to public-key cryptography
- Demonstrations of computation on encrypted data
- Comparison of additive HE, partially homomorphic encryption, and FHE

## Security disclaimer

This project is for education and experimentation only. Do not submit sensitive or confidential data. Do not deploy it as a production cryptographic service. The app is not a security audit, does not implement a complete secure protocol, and does not provide production key storage, access control, side-channel protection, or operational hardening. Production use requires specialist cryptographic review and an appropriate threat model.

## Technology stack

- Python
- Streamlit
- `phe` (Python Paillier)
- pandas

## License

Choose and add an appropriate open-source license before publishing the repository.
