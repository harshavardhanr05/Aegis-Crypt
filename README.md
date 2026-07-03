# 🔐 AegisCrypt

> **Post-Quantum Secure File & Message Transfer — No Certificate Authorities. No Classical Crypto. No Compromise.**

AegisCrypt is a peer-to-peer encrypted communication platform built from the ground up around **NIST-standardized post-quantum cryptography**. It replaces traditional PKI (Public Key Infrastructure) with a self-hosted, tamper-evident **blockchain key directory**, making it resilient against both classical and quantum adversaries.

---

## ✨ What Makes It Different

| Feature | Traditional Tools | AegisCrypt |
|---|---|---|
| Key Exchange | RSA / ECDH (quantum-vulnerable) | **ML-KEM-768** (NIST FIPS 203) |
| Key Registry | Certificate Authorities | **SHA3-256 Hash-Chained Blockchain** |
| Encryption | AES (often key-transport via RSA) | **AES-256-GCM** with quantum-derived keys |
| Trust Model | Third-party CAs | **Decentralized, self-verifying ledger** |
| Monitoring | None | **Real-time Streamlit dashboard** |

---

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                    AegisCrypt Server                    │
│                                                         │
│  ┌──────────────┐  ┌─────────────────┐  ┌───────────┐  │
│  │  ML-KEM-768  │  │  Blockchain     │  │ Streamlit │  │
│  │  Key Exchange│  │  Ledger (SQLite)│  │ Dashboard │  │
│  └──────────────┘  └─────────────────┘  └───────────┘  │
│           │                  │                          │
│  ┌────────▼──────────────────▼──────────────────────┐   │
│  │              TunnelManager (TCP + AES-GCM)       │   │
│  └──────────────────────────┬───────────────────────┘   │
└─────────────────────────────┼───────────────────────────┘
                              │
           ┌──────────────────┼──────────────────┐
           │                                     │
    ┌──────▼──────┐                      ┌───────▼──────┐
    │  Client A   │                      │   Client B   │
    │  Dashboard  │◄─── E2E Encrypted ──►│   Dashboard  │
    └─────────────┘    File & Messages   └──────────────┘
```

---

## 🔬 Core Technologies

### 🧬 Post-Quantum Key Exchange — ML-KEM-768
- Implements **NIST FIPS 203 (ML-KEM-768)** via the [Open Quantum Safe](https://openquantumsafe.org/) library
- **1184-byte** public keys, **2400-byte** private keys, **1088-byte** ciphertexts
- Node IDs derived as `SHA3-256(public_key)` — deterministic, collision-resistant
- Falls back gracefully to `Kyber768` if the host liboqs version uses legacy naming

### 🔒 Symmetric Encryption — AES-256-GCM
- All tunnel traffic encrypted with **AES-256-GCM** (authenticated encryption)
- Session keys derived from the ML-KEM shared secret — no classical key transport
- Full authentication tag verification; `AuthenticationError` raised on tampered ciphertext

### ⛓️ Blockchain Key Directory
- **Replaces Certificate Authorities** with a locally replicated, append-only chain
- Every block stores: `node_id`, `public_key`, `timestamp`, `key_version`, and `SHA3-256` hash links
- Dual persistence: **SQLite** (transactional) + **JSON** (atomic rename, human-readable)
- Chain integrity verified on startup and periodically at runtime
- Supports **key rotation** (incremental `key_version`) and **network sync** across peers

### 📡 Network Layer
- Custom binary packet protocol with typed packet headers (`PacketType`, `ControlType`)
- Server routes encrypted payloads between clients without ever decrypting content
- Supports: **direct messages**, **broadcasts**, **chunked file transfers**, and **admin kick commands**

### 📊 Real-Time Dashboards (Streamlit)
- **Server Dashboard**: Connected clients, blockchain explorer, network bandwidth, exchange log
- **Client Dashboard**: Send messages/files, view peers, blockchain sync status, network stats

---

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- `liboqs` (Open Quantum Safe) — see [installation guide](https://github.com/open-quantum-safe/liboqs-python)

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Run the Server

```bash
# macOS / Linux
bash start_server.sh

# Windows
start_server.bat
```

### Run a Client

```bash
# Client 1
bash start_client.sh

# Client 2 (different config/port)
bash start_client2.sh
```

Dashboards will be available at the ports configured in `config/server.json` and `config/client.json`.

---

## 📁 Project Structure

```
aegis-crypt/
├── aegiscrypt_server.py      # Server entry point
├── aegiscrypt_client.py      # Client entry point
├── crypto/
│   ├── kem.py                # ML-KEM-768 key encapsulation
│   └── symmetric.py          # AES-256-GCM cipher
├── blockchain/
│   └── ledger.py             # Hash-chained blockchain ledger
├── network/
│   ├── tunnel.py             # TLS-free encrypted tunnel manager
│   ├── protocol.py           # Packet types and framing
│   ├── file_transfer.py      # Chunked encrypted file transfer
│   └── messaging.py          # Encrypted messaging engine
├── gui/
│   ├── server_dashboard.py   # Streamlit server UI
│   └── client_dashboard.py   # Streamlit client UI
├── monitor/
│   └── stats.py              # Real-time bandwidth stats collector
├── shared/
│   └── state.py              # Shared state & inter-process bridge
└── config/
    ├── server.json           # Server configuration
    └── client.json           # Client configuration
```

---

## 🛡️ Security Design

- **No RSA. No ECDH. No classical key exchange.** Every session key is derived from ML-KEM-768.
- **No CAs.** Trust is established through the local blockchain — any client can independently verify any peer's key has not been tampered with.
- **Forward secrecy by design.** Fresh keypairs on every session; old sessions cannot be decrypted if a private key is later compromised.
- **Tamper detection.** Any modification to a historical blockchain entry immediately breaks all subsequent SHA3-256 hash links.

---

## 📦 Dependencies

| Package | Purpose |
|---|---|
| `oqs >= 0.9.0` | ML-KEM-768 via Open Quantum Safe |
| `cryptography >= 42.0.0` | AES-256-GCM symmetric encryption |
| `streamlit >= 1.35.0` | Real-time web dashboards |
| `plotly >= 5.20.0` | Interactive charts in dashboards |
| `pandas >= 2.2.0` | Data handling for analytics |
| `streamlit-autorefresh` | Live dashboard auto-refresh |

---

## 🔮 Roadmap

- [ ] ML-DSA (NIST FIPS 204) digital signatures for message authentication
- [ ] Multi-server federated blockchain sync
- [ ] End-to-end encrypted group channels
- [ ] Mobile client (Flutter)

---

## 📄 License

This project is for educational and research purposes. See `LICENSE` for details.

---

<p align="center">
  Built with post-quantum security in mind. Ready for the age of quantum computing.
</p>
