<!-- ═══════════════════════════════════════════════════════════════════════ -->
<!-- AegisCrypt: Quantum-Safe VPN with Blockchain-Based Key Management     -->
<!-- Project Report — Part 1 of 2                                          -->
<!-- Min 25 Pages | Academic Submission Format                             -->
<!-- ═══════════════════════════════════════════════════════════════════════ -->

<div align="center">

# AegisCrypt

## Quantum-Safe VPN with Blockchain-Based Key Management

---

### A Project Report

Submitted in partial fulfilment of the requirements for the degree of

**Bachelor of Technology / Master of Technology in Computer Science and Engineering**

---

| | |
|---|---|
| **Project Title** | AegisCrypt — Quantum-Safe VPN with Blockchain-Based Key Management |
| **Document Type** | Project Technical Report |
| **Version** | 1.0.0 |
| **Classification** | Academic Submission |
| **Primary Language** | Python 3.11+ (Core) + Streamlit 1.35+ (GUI) |
| **Target Platforms** | Windows 10/11, macOS 12+ |
| **Date of Submission** | April 2026 |

---

*Submitted by: [Student Name(s)]*
*Roll No.: [Roll Number]*
*Guided by: [Guide Name], [Designation]*
*Department of Computer Science and Engineering*
*[Institution Name], [City] — [Year]*

</div>

---
---

<div align="center">

## Declaration by the Candidate

</div>

I/We hereby declare that the project report entitled **"AegisCrypt: Quantum-Safe VPN with Blockchain-Based Key Management"** submitted to the Department of Computer Science and Engineering, [Institution Name], is a record of original work done by me/us under the guidance of [Guide Name], [Designation], Department of CSE. This report has not been submitted elsewhere for the award of any degree, diploma, fellowship, or any similar title or prize.

We also declare that all code, diagrams, and analyses presented in this document are the original work of the candidate(s), and all third-party libraries and references used have been duly cited.

---

| | |
|---|---|
| **Date:** | April 2026 |
| **Place:** | [City] |
| **Candidate(s):** | [Signature] |
| **Guide:** | [Signature] |

---
---

<div align="center">

## Abstract

</div>

The rapid advancement of quantum computing poses a fundamental and existential threat to the cryptographic foundations that underpin the security of virtually all modern digital communication systems. Widely deployed classical algorithms — including RSA-2048, ECDH, and ECDSA — derive their security from the computational hardness of integer factorization and discrete logarithm problems, both of which are solvable in polynomial time by Shor's Algorithm on a sufficiently powerful quantum computer. The "Harvest Now, Decrypt Later" (HNDL) attack strategy further elevates this risk: adversaries are already collecting and archiving encrypted network traffic today, with the intent to decrypt it once quantum hardware matures.

**AegisCrypt** is a Quantum-Safe Virtual Private Network (VPN) system designed from the ground up to eliminate all classical cryptographic dependencies. The system employs **ML-KEM-768** (Module-Lattice-based Key Encapsulation Mechanism, formerly CRYSTALS-Kyber), which was standardized by the National Institute of Standards and Technology (NIST) as FIPS 203 in August 2024, as its sole key exchange mechanism. Symmetric data in transit is encrypted using **AES-256-GCM** (Galois/Counter Mode), which retains its 128-bit quantum security level even against Grover's Algorithm.

A second, equally critical innovation in AegisCrypt is the complete elimination of Certificate Authorities (CAs) in favour of a **decentralized, append-only, SHA3-256 hash-chained blockchain ledger** for public key registration and tamper-evident identity verification. Every participating node independently maintains a replica of this ledger, and any attempt to modify a past key registration would immediately and detectably break the cryptographic hash chain.

The system is implemented in Python, with a real-time, animated Streamlit dashboard for both the server and client. It supports encrypted real-time messaging, high-capacity chunked file transfer with SHA3-256 integrity verification, live network monitoring with bandwidth and latency metrics, and a server-side admin panel with client management and blockchain audit capabilities.

This report presents the complete architecture, design rationale, cryptographic pipeline, module-by-module implementation analysis, system simulation results with captured dashboards, and a comprehensive evaluation against security requirements.

**Keywords:** Post-Quantum Cryptography, ML-KEM-768, Kyber, AES-256-GCM, Blockchain, VPN, NIST FIPS 203, Key Encapsulation Mechanism, SHA3-256, Quantum-Safe, HKDF, Streamlit, Network Security, Open Quantum Safe.

---
---

## Table of Contents

| # | Chapter / Section | Page |
|---|---|---|
| | **Abstract** | 3 |
| | **Table of Contents** | 4 |
| | **List of Tables** | 5 |
| | **List of Figures** | 5 |
| **1** | **Introduction** | 6 |
| 1.1 | Problem Statement | 6 |
| 1.2 | Project Objectives | 7 |
| 1.3 | Scope | 7 |
| 1.4 | Definitions, Acronyms & Abbreviations | 7 |
| **2** | **System Architecture** | 8 |
| 2.1 | High-Level Architecture | 8 |
| 2.2 | Project Module Structure | 9 |
| 2.3 | Network Topology | 10 |
| 2.4 | Technology Stack | 10 |
| **3** | **Post-Quantum Cryptographic Engine** | 11 |
| 3.1 | Motivation: The Quantum Threat | 11 |
| 3.2 | ML-KEM-768 (Kyber) — Theory & Implementation | 12 |
| 3.3 | AES-256-GCM Symmetric Encryption | 14 |
| 3.4 | HKDF Key Derivation | 15 |
| 3.5 | Wire Packet Format | 15 |
| **4** | **Blockchain Key Management Ledger** | 16 |
| 4.1 | Design Rationale: Replacing Certificate Authorities | 16 |
| 4.2 | Block Structure | 17 |
| 4.3 | Genesis Block and Hash Chain | 17 |
| 4.4 | Chain Integrity Verification | 18 |
| 4.5 | Blockchain Synchronization Protocol | 18 |
| 4.6 | Persistence: SQLite + JSON | 19 |
| **5** | **Encrypted VPN Tunnel Manager** | 19 |
| 5.1 | ML-KEM-768 Handshake Protocol | 19 |
| 5.2 | Packet Routing Engine | 21 |
| 5.3 | Heartbeat and Connection Management | 21 |
| **6** | **Secure Messaging Engine** | 22 |
| 6.1 | Message Lifecycle | 22 |
| 6.2 | SQLite Message Persistence | 22 |
| **7** | **Secure File Transfer Engine** | 23 |
| 7.1 | Chunked Transfer Architecture | 23 |
| 7.2 | SHA3-256 Integrity Verification | 23 |
| **8** | **Real-Time Network Monitoring** | 24 |
| **9** | **Graphical User Interface (Streamlit Dashboards)** | 25 |
| 9.1 | Server Dashboard | 25 |
| 9.2 | Client Dashboard | 26 |
| **10** | **System Simulation & Results** | 27 |
| 10.1 | Simulation Setup | 27 |
| 10.2 | Network Monitoring | 27 |
| 10.3 | Blockchain Ledger Validation | 28 |
| 10.4 | Secure Messaging | 29 |
| 10.5 | Secure File Transfer | 30 |
| **11** | **Security Analysis** | 31 |
| 11.1 | Threat Model | 31 |
| 11.2 | Quantum Resistance Evaluation | 32 |
| 11.3 | Non-Functional Requirements | 32 |
| **12** | **Conclusion & Future Work** | 33 |
| | **References** | 34 |

---

## List of Tables

| Table No. | Title |
|---|---|
| Table 1.1 | Definitions, Acronyms and Abbreviations |
| Table 2.1 | Module-to-File Mapping |
| Table 2.2 | Technology Stack Summary |
| Table 3.1 | Cryptographic Algorithm Summary |
| Table 3.2 | ML-KEM-768 Key/Ciphertext Byte Sizes |
| Table 3.3 | AES-GCM Wire Packet Format |
| Table 4.1 | Blockchain Block Field Specification |
| Table 5.1 | Handshake Packet Type Constants |
| Table 5.2 | Protocol Error Codes |
| Table 7.1 | File Transfer Packet Types |
| Table 9.1 | AegisCrypt GUI Design System Colors |
| Table 11.1 | Threat Model: Attack Vectors and Mitigations |
| Table 11.2 | Non-Functional Specification Compliance |

---

## List of Figures

| Figure No. | Caption |
|---|---|
| Figure 1 | AegisCrypt High-Level System Architecture |
| Figure 2 | ML-KEM-768 Handshake Protocol Sequence |
| Figure 3 | Blockchain Hash-Chain Block Structure |
| Figure 4 | Server Traffic Analytics Dashboard |
| Figure 5 | Client 1 Network Monitor |
| Figure 6 | Synchronized Blockchain Ledger (Client View) |
| Figure 7 | Client Peer Directory |
| Figure 8 | Client 2 Receiving Secure Message |
| Figure 9 | Server Client Exchange Monitor |
| Figure 10 | Client 1 Secure File Transfer (Sending) |
| Figure 11 | Client 2 Secure File Transfer (Verified) |
| Figure 12 | Server Blockchain Audit Panel |

---
---

# Chapter 1: Introduction

## 1.1 Problem Statement

Modern secure communication relies almost entirely on asymmetric cryptographic algorithms such as RSA-2048 and Elliptic Curve Diffie-Hellman (ECDH). The mathematical security of these algorithms is grounded in problems — integer factorization and discrete logarithm — that are computationally infeasible for classical computers. However, Peter Shor's 1994 algorithm demonstrates that a fault-tolerant quantum computer can solve both problems in **polynomial time**, rendering RSA and ECC-based systems completely vulnerable.

More alarmingly, the **"Harvest Now, Decrypt Later" (HNDL)** attack is not a theoretical future possibility — it is happening today. Intelligence agencies and state-sponsored actors are known to capture and archive currently encrypted network traffic, expecting to decrypt it years or decades in the future when quantum hardware matures. This means that **data encrypted today with classical algorithms is already compromised**.

Existing VPN solutions (e.g., OpenVPN, WireGuard) rely on classical ECDH/RSA for key exchange, making them entirely vulnerable to this threat. Furthermore, traditional key management and node authentication depend on Certificate Authorities (CAs), which represent a critical single point of failure: a compromised CA invalidates trust across the entire network, as evidenced by the DigiNotar breach (2011) and Comodo compromise (2011).

**AegisCrypt** addresses both of these fundamental security failures simultaneously: by replacing all classical key exchange with NIST-standardized post-quantum KEM, and by replacing the CA model with a tamper-evident, decentralized blockchain ledger.

## 1.2 Project Objectives

The primary objectives of the AegisCrypt project are as follows:

1. **Implement Pure Post-Quantum Security:** Deploy **ML-KEM-768** (NIST FIPS 203) as the exclusive key exchange mechanism, with zero classical cryptographic dependencies.
2. **Eliminate Certificate Authorities:** Replace the CA-based trust model with a **SHA3-256 hash-chained blockchain ledger** replicated across all nodes.
3. **End-to-End Authenticated Encryption:** Encrypt all data-in-transit using **AES-256-GCM**, providing both confidentiality and integrity for every packet.
4. **Secure High-Capacity File Transfer:** Support chunked, multi-threaded file transfer with per-file SHA3-256 integrity verification.
5. **Real-Time Encrypted Messaging:** Provide a persistent, quantum-safe messaging system with SQLite storage and real-time display.
6. **Live Network Observability:** Implement real-time monitoring of bandwidth, packet counts, and PING/PONG latency over a 60-second rolling window.
7. **Modern Animated GUI:** Deliver a fully functional Streamlit dashboard for both server and client, enabling non-technical operators to manage the network.

## 1.3 Scope

The AegisCrypt system encompasses:

- A **Server Application** that acts as the central routing hub, manages the canonical blockchain ledger, and exposes a Streamlit admin dashboard.
- A **Client Application** that connects to the server VPN, participates in the ML-KEM handshake, and sends/receives encrypted messages and files.
- A **Shared Cryptographic Core** library (`crypto/`) implementing ML-KEM-768, AES-256-GCM, and HKDF — used by both server and client.
- A **Shared Blockchain Ledger** module (`blockchain/`) deployed identically on every node.
- A **Protocol Layer** (`network/`) defining the binary wire format, packet types, and all handshake sequences.

## 1.4 Definitions, Acronyms, and Abbreviations

**Table 1.1: Definitions, Acronyms and Abbreviations**

| Acronym / Term | Definition |
|---|---|
| **ML-KEM-768** | Module-Lattice-based Key Encapsulation Mechanism, security level 768 — standardized as NIST FIPS 203 (formerly CRYSTALS-Kyber-768) |
| **AES-256-GCM** | Advanced Encryption Standard, 256-bit key, Galois/Counter Mode — provides authenticated symmetric encryption |
| **HKDF** | HMAC-based Key Derivation Function — derives AES/HMAC keys from the ML-KEM shared secret |
| **SHA3-256** | Secure Hash Algorithm 3 (Keccak), 256-bit output — used for blockchain hashing, Node ID generation, file integrity |
| **KEM** | Key Encapsulation Mechanism — cryptographic protocol for securely exchanging a symmetric key |
| **HNDL** | Harvest Now, Decrypt Later — adversaries capture ciphertext today to decrypt post-quantum |
| **VPN** | Virtual Private Network — encrypted tunnel between network nodes |
| **CA** | Certificate Authority — trusted third party (deliberately eliminated in AegisCrypt) |
| **Node** | Any registered participant in the AegisCrypt network (server or client) |
| **Blockchain Ledger** | Append-only, SHA3-256 hash-chained list of blocks, each containing a node's ML-KEM public key |
| **liboqs** | Open Quantum Safe library — C library with Python bindings for NIST post-quantum algorithms |
| **Streamlit** | Python-native web framework for reactive data applications, used as the GUI layer |
| **Chunk** | A fixed 1 MB segment of a file used in chunked file transfer |
| **Genesis Block** | The first block (index 0) of the blockchain, created by the server with its own public key |
| **Node ID** | `SHA3-256(public_key)` — 64-char hex string, the unique network identifier for a node |
| **SRS / NFS** | Software Requirements Specification / Non-Functional Specification |

---
---

# Chapter 2: System Architecture

## 2.1 High-Level Architecture

AegisCrypt is composed of two independently launched applications — a **Server** and one or more **Clients** — sharing a common cryptographic library and protocol layer. The server functions as the network hub: all client-to-client data must transit through the server, which decrypts the routing metadata, re-encrypts with the destination client's session key, and forwards.

Every node independently maintains an identical replica of the blockchain ledger. The server holds the canonical copy; clients synchronize on connection and receive live updates.

![Figure 1: AegisCrypt High-Level System Architecture](/Users/harsh/.gemini/antigravity/brain/5d9b0faa-411b-405d-88fd-4dadea4c38fe/aegiscrypt_architecture_1776046433272.png)

*Figure 1: AegisCrypt High-Level System Architecture — hub-and-spoke topology with ML-KEM-768 encrypted tunnels and replicated Blockchain Ledger.*

**Core Architectural Principles:**
- All inter-node traffic is AES-256-GCM encrypted with ML-KEM-768 derived session keys.
- The blockchain ledger is append-only and replicated — no central authority controls it.
- Data routing path: `Client A → Server (decrypt + route + re-encrypt) → Client B`.
- The server never reads plaintext message content — it routes on the protocol layer only.
- Every public key registration is immutably recorded in every node's local blockchain.

## 2.2 Project Module Structure

**Table 2.1: Module-to-File Mapping**

| Module File | Responsibility |
|---|---|
| `aegiscrypt_server.py` | Main server entry point: socket listener, client registry, dashboard launch, blockchain integrity loop |
| `aegiscrypt_client.py` | Main client entry point: tunnel lifecycle, command loop, Streamlit dashboard launch |
| `crypto/kem.py` | ML-KEM-768 key generation, encapsulation, decapsulation via `liboqs` |
| `crypto/symmetric.py` | AES-256-GCM encrypt/decrypt, HKDF derivation, binary wire packet builder/parser |
| `blockchain/ledger.py` | Blockchain data model, SHA3-256 hash chaining, registration, verification, dual persistence |
| `network/tunnel.py` | VPN Tunnel Manager: encrypted TCP connections, ML-KEM handshake state machine, packet dispatch |
| `network/messaging.py` | Encrypted messaging: JSON envelope, SQLite persistence, routing to TunnelManager |
| `network/file_transfer.py` | Chunked transfer: ThreadPoolExecutor, FILE_HEADER/CHUNK/ACK protocol, SHA3-256 integrity |
| `network/protocol.py` | Protocol constants: PacketType, ControlType, ErrorCode; socket primitives (`recv_packet`) |
| `monitor/stats.py` | Real-time stats: 60-second rolling window bandwidth samples, PING/PONG RTT |
| `gui/server_dashboard.py` | Streamlit server GUI: client management, blockchain audit, traffic analytics |
| `gui/client_dashboard.py` | Streamlit client GUI: connection status, peers, messaging, file transfers, monitor |
| `gui/components.py` | Shared custom CSS, Dark Theme constants, animated UI components |
| `shared/state.py` | Shared IPC state object for backend ↔ Streamlit dashboard process communication |
| `config/server.json` | Server config: host, port, max clients, blockchain paths, log paths |
| `config/client.json` | Client config: server address, username, dashboard port, downloads directory |

## 2.3 Network Topology

The network uses a **hub-and-spoke topology** where the Server is the hub. All traffic between any two clients is routed through the server. The server maintains a routing table mapping `Node ID → {socket, AES session key, username, connection metadata}`. Every packet carries the destination Node ID; the server decrypts the inner frame, identifies the destination, and re-encrypts with that client's unique session key before forwarding.

```
                    ┌─────────────────────────┐
                    │     AegisCrypt Server     │
                    │   🔗 Blockchain Ledger    │
                    │   📊 Analytics Dashboard  │
                    └───────────┬──────────────┘
                    ╔═══════════╩════════════╗
                    ║  AES-256-GCM Tunnels   ║
                    ║  ML-KEM-768 Key Exch.  ║
                    ╚═══════╦════════╦═══════╝
                    ┌───────┘        └───────┐
             ┌──────┴──────┐          ┌──────┴──────┐
             │Client 1:    │          │Client 2:    │
             │Harsh        │          │AegisClient_2│
             │Port: 8502   │          │Port: 8503   │
             └─────────────┘          └─────────────┘
```

## 2.4 Technology Stack

**Table 2.2: Technology Stack Summary**

| Layer | Technology | Version | Purpose |
|---|---|---|---|
| **Post-Quantum KEM** | `oqs` (liboqs bindings) | ≥ 0.9.0 | ML-KEM-768 key generation, encapsulation, decapsulation |
| **Symmetric Crypto** | `cryptography` (PyCA) | ≥ 42.0.0 | AES-256-GCM AEAD, HKDF-SHA256 key derivation |
| **GUI** | `streamlit` | ≥ 1.35.0 | Reactive web dashboard for server and client |
| **Charts** | `plotly` | ≥ 5.20.0 | Real-time bandwidth charts, graphs |
| **Data** | `pandas` | ≥ 2.2.0 | DataFrame for blockchain tables |
| **Auto-Refresh** | `streamlit-autorefresh` | ≥ 1.0.1 | Periodic refresh without page reload |
| **Persistence** | `sqlite3` (stdlib) | Built-in | Message history, blockchain block storage |
| **Language** | Python | 3.11+ | Primary implementation language |
| **OS Support** | Windows 10/11, macOS 12+ | — | Cross-platform deployment |

---
---

# Chapter 3: Post-Quantum Cryptographic Engine

## 3.1 Motivation: The Quantum Threat

Classical asymmetric cryptography is fundamentally incompatible with the post-quantum era. The table below summarizes the impact of quantum algorithms on commonly deployed cryptographic systems:

**Table 3.1: Cryptographic Algorithm Summary**

| Algorithm | Classical Difficulty | Quantum Attack | Post-Quantum Status | AegisCrypt Usage |
|---|---|---|---|---|
| **RSA-2048** | Integer Factorization | Shor's Algorithm (Polynomial) | BROKEN | ❌ Not Used |
| **ECDH / ECDSA** | Discrete Logarithm | Shor's Algorithm (Polynomial) | BROKEN | ❌ Not Used |
| **AES-256** | Brute force (2²⁵⁶) | Grover's (2¹²⁸) | 128-bit — Secure | ✅ GCM mode |
| **SHA3-256** | Preimage (2²⁵⁶) | Grover's (2¹²⁸) | 128-bit — Secure | ✅ Hashing |
| **ML-KEM-768** | Module-LWE (lattice) | No known quantum attack | 128-bit IND-CCA2 | ✅ Primary KEM |
| **HKDF-SHA256** | PRF security | None applicable | 128-bit — Secure | ✅ Key Derivation |

AegisCrypt eliminates RSA and ECDH entirely. There is **no hybrid scheme with classical fallback** — the system provides pure post-quantum security.

## 3.2 ML-KEM-768 (Kyber) — Theory and Implementation

### 3.2.1 Theoretical Background

ML-KEM-768 is built on the **Module Learning With Errors (Module-LWE)** problem. Given a matrix **A** ∈ ℤₙᵐˣⁿ and a vector **b = As + e** (where **s** is a secret vector and **e** is a small-norm error vector), it is computationally infeasible to recover **s** — even for a quantum computer, as no polynomial-time quantum algorithm for generic lattice problems is known.

The algorithm was designed by Avanzi, Bos, Ducas, Kiltz, Lepoint, Lyubashevsky et al. as CRYSTALS-Kyber, selected by NIST after a 6-year competition, and standardized in **FIPS 203 (August 2024)**. Its security level is **IND-CCA2 at NIST Level 3** (~128 quantum bits).

### 3.2.2 Key and Ciphertext Sizes

**Table 3.2: ML-KEM-768 Key and Ciphertext Byte Sizes**

| Parameter | Size (Bytes) | Description |
|---|---|---|
| **Public Key** | **1,184** | Transmitted during handshake; registered on blockchain |
| **Private Key** | **2,400** | Kept exclusively in memory; never written to disk |
| **Ciphertext** | **1,088** | Sent to peer during the encapsulation phase |
| **Shared Secret** | **32** | Independently recovered by both parties; used to derive session keys |

### 3.2.3 Implementation in `crypto/kem.py`

The `QuantumKeyExchange` class wraps the `oqs.KeyEncapsulation` context manager:

```python
class QuantumKeyExchange:
    def generate_keypair(self) -> tuple:
        # Returns (public_key: bytes[1184], private_key: bytes[2400])
        with oqs.KeyEncapsulation(self.algo) as kem:
            public_key = kem.generate_keypair()
            private_key = kem.export_secret_key()
        return public_key, private_key

    def encapsulate(self, public_key: bytes) -> tuple:
        # Returns (ciphertext: bytes[1088], shared_secret: bytes[32])
        with oqs.KeyEncapsulation(self.algo) as kem:
            ciphertext, shared_secret = kem.encap_secret(public_key)
        return ciphertext, shared_secret

    def decapsulate(self, ciphertext: bytes, private_key: bytes) -> bytes:
        # Returns shared_secret: bytes[32] — identical on both sides
        with oqs.KeyEncapsulation(self.algo, secret_key=private_key) as kem:
            shared_secret = kem.decap_secret(ciphertext)
        return shared_secret

    @staticmethod
    def compute_node_id(public_key: bytes) -> str:
        return hashlib.sha3_256(public_key).hexdigest()  # 64-char hex
```

The implementation gracefully detects the liboqs version, trying `'ML-KEM-768'` first then falling back to `'Kyber768'`, ensuring cross-platform compatibility without code changes.

Node IDs are deterministically derived as `SHA3-256(public_key)`, tying the identity directly to the cryptographic key — no external party can claim an identity that doesn't correspond to a valid key.

### 3.2.4 ML-KEM-768 Handshake Protocol Sequence

![Figure 2: ML-KEM-768 Handshake Protocol Sequence](/Users/harsh/.gemini/antigravity/brain/5d9b0faa-411b-405d-88fd-4dadea4c38fe/kem_handshake_flow_1776046467183.png)

*Figure 2: Complete ML-KEM-768 Handshake Protocol — bidirectional key encapsulation that establishes the AES-256-GCM tunnel session keys. Both parties independently derive identical session keys without ever transmitting the secret.*

The session secret is the XOR of both parties' independently encapsulated secrets:
```python
session_secret = bytes(a ^ b for a, b in zip(server_ss, client_ss))
aes_key, hmac_key = AESCipher.derive_keys(session_secret, hkdf_salt)
```

This **reciprocal enhanced** design means even if one side's encapsulation is somehow compromised (theoretically), the session secret remains protected by the other side's independent contribution.

## 3.3 AES-256-GCM Symmetric Encryption

Once a session key is established, all data is encrypted with **AES-256-GCM** (Galois/Counter Mode). GCM is an Authenticated Encryption with Associated Data (AEAD) scheme providing:
- **Confidentiality:** Ciphertext is computationally indistinguishable from random bits.
- **Integrity + Authenticity:** A 128-bit authentication tag is computed over the ciphertext. A single-bit modification is immediately detected and the packet rejected.

```python
@staticmethod
def encrypt(plaintext: bytes, aes_key: bytes) -> tuple:
    nonce = os.urandom(12)          # 96-bit random nonce per packet
    aesgcm = AESGCM(aes_key)
    ciphertext_with_tag = aesgcm.encrypt(nonce, plaintext, None)
    return nonce, ciphertext_with_tag

@staticmethod
def decrypt(nonce, ciphertext_with_tag, aes_key) -> bytes:
    aesgcm = AESGCM(aes_key)
    try:
        return aesgcm.decrypt(nonce, ciphertext_with_tag, None)
    except InvalidTag:
        raise AuthenticationError("GCM authentication tag invalid.")
```

A **fresh, cryptographically random 12-byte nonce** is generated with `os.urandom()` for every single packet, guaranteeing the (key, nonce) pair is never reused — the fundamental security requirement for GCM.

## 3.4 HKDF Key Derivation

The raw 32-byte ML-KEM shared secret is not used directly. **HKDF-SHA256** derives two independent keys:

```python
# AES key
hkdf_aes  = HKDF(algorithm=hashes.SHA256(), length=32,
                  salt=salt, info=b'aegiscrypt-aes-v1')
aes_key   = hkdf_aes.derive(shared_secret)

# HMAC key  
hkdf_hmac = HKDF(algorithm=hashes.SHA256(), length=32,
                  salt=salt, info=b'aegiscrypt-hmac-v1')
hmac_key  = hkdf_hmac.derive(shared_secret)
```

The `info` domain separators (`b'aegiscrypt-aes-v1'`, `b'aegiscrypt-hmac-v1'`) ensure the two derived keys are cryptographically independent — a standard best practice that prevents cross-context key correlation attacks. The 32-byte `salt` is a random value exchanged during the handshake.

## 3.5 Wire Packet Format

Every encrypted packet follows a fixed binary format:

**Table 3.3: AES-GCM Wire Packet Format**

| Field | Size (Bytes) | Encoding | Description |
|---|---|---|---|
| **Packet Length** | 4 | Big-endian uint32 | Total body length. Receiver reads this first. |
| **Packet Type** | 1 | Enum byte | e.g., 0x05=MESSAGE, 0x06=FILE_HEADER, 0x09=BLOCKCHAIN_SYNC |
| **Nonce** | 12 | Raw bytes | Random per-packet AES-GCM nonce. Never reused. |
| **Ciphertext** | Variable | AES-256-GCM | Encrypted payload. |
| **Auth Tag** | 16 | Raw bytes | GCM authentication tag. Packet rejected on mismatch. |

A 500 MB packet body safety limit (`if body_len > 500 * 1024 * 1024`) in `recv_packet()` prevents memory exhaustion from malformed packets.

---
---

# Chapter 4: Blockchain Key Management Ledger

## 4.1 Design Rationale: Replacing Certificate Authorities

Traditional VPN and TLS systems delegate public key authenticity to Certificate Authorities (CAs) — a trusted third party that signs certificates. This architecture has a fundamental flaw: **the CA is a single point of failure**.

Historical precedents:
- **DigiNotar (2011):** Dutch CA compromised; attacker issued fraudulent Google HTTPS certificates used to intercept ~300,000 Iranian Gmail users.
- **Comodo (2011):** Nine fraudulent certificates issued for Google, Skype and others.
- **Symantec (2017):** Google/Mozilla revoked trust in all Symantec certificates due to misissuance.

AegisCrypt replaces the CA with a **decentralized, append-only, SHA3-256 hash-chained blockchain ledger**:

| Property | Description |
|---|---|
| **No central authority** | Every node holds a complete, independently verifiable replica |
| **Append-only** | Blocks can only be added, never removed or modified |
| **Tamper-evidency** | Modifying any past block breaks the SHA3-256 hash chain at the point of modification |
| **Deterministic identity** | Node ID = SHA3-256(public_key) — no external party can claim an un-keyed identity |

## 4.2 Block Structure

**Table 4.1: Blockchain Block Field Specification**

| Field | Type / Size | Description |
|---|---|---|
| `block_index` | Integer | Sequential block number (0 = Genesis Block) |
| `timestamp` | Float (Unix epoch) | UTC timestamp; monotonically non-decreasing |
| `node_id` | String (hex, 64 chars) | SHA3-256(public_key) — unique network identifier |
| `public_key_b64` | String (Base64) | ML-KEM-768 Public Key (1184 bytes) encoded for storage |
| `previous_hash` | String (hex, 64 chars) | SHA3-256 of the previous block — creates the immutable chain |
| `block_hash` | String (hex, 64 chars) | SHA3-256 of all other fields combined — block's fingerprint |
| `key_version` | Integer | 0 = initial registration; incremented on each key rotation |
| `node_type` | Enum | `'SERVER'` or `'CLIENT'` |

## 4.3 Genesis Block and Hash Chain

![Figure 3: Blockchain Hash-Chain Block Structure](/Users/harsh/.gemini/antigravity/brain/5d9b0faa-411b-405d-88fd-4dadea4c38fe/blockchain_block_structure_1776046484201.png)

*Figure 3: The AegisCrypt Blockchain showing three linked blocks. Each block's `previous_hash` contains the SHA3-256 hash of the preceding block. Modifying Block 1 immediately invalidates Block 2's chain link, making tampering instantly detectable by any node.*

The **Genesis Block** (`block_index = 0`) is created on first server startup. Its `previous_hash` is the sentinel `"0" × 64`. It registers the server's own ML-KEM-768 public key.

The `block_hash` computation:
```
block_hash = SHA3-256(
    str(block_index) || str(timestamp) || node_id ||
    public_key_b64  || previous_hash  || str(key_version) || node_type
)
```
(All fields UTF-8 concatenated, no delimiter. Field order is fixed and immutable.)

## 4.4 Chain Integrity Verification

The `BlockchainLedger.verify_chain()` method performs a complete re-derivation of every hash:

```python
def verify_chain(self) -> tuple:
    for i, block in enumerate(chain):
        expected = _compute_hash(
            block.block_index, block.timestamp, block.node_id,
            block.public_key_b64, block.previous_hash,
            block.key_version, block.node_type
        )
        if block.block_hash != expected:
            return False, f"Block {i} hash mismatch — chain is TAMPERED"
        if i > 0 and block.previous_hash != chain[i-1].block_hash:
            return False, f"Block {i} broken chain link"
    return True, f"Chain valid. {len(chain)} blocks verified."
```

The server runs this on a background thread **every 60 seconds**. If tampering is detected, the event is logged as `CRITICAL` and a dashboard alert is raised.

## 4.5 Blockchain Synchronization Protocol

On every new client connection:

1. **Server sends** the full serialized blockchain as JSON in a `BLOCKCHAIN_SYNC` packet.
2. **Client calls** `ledger.merge_from_sync(json_str)`:
   - Existing blocks (by `block_index`) are skipped.
   - New blocks are validated by re-deriving `block_hash` and verifying the chain link.
   - Only verified blocks are appended.
3. **Server broadcasts** `BLOCKCHAIN_SYNC` to all clients whenever a new block is added.

All nodes always maintain a **consistent, verified identity ledger** without trusting the server beyond the hash chain.

## 4.6 Persistence: SQLite + JSON Dual Storage

| Format | File | Purpose |
|---|---|---|
| **SQLite** | `data/blockchain.db` | Indexed queries, transactional writes, fast startup load |
| **JSON** | `data/blockchain.json` | Human-readable audit log, portable backup |

JSON writes use an **atomic temp-file-then-rename pattern** to guarantee no partial write can corrupt the ledger during a crash:
```python
tmp = self._json_path.with_suffix('.tmp')
json.dump([b.to_dict() for b in self._chain], open(tmp, 'w'), indent=2)
os.replace(str(tmp), str(self._json_path))  # atomic on POSIX + Windows
```

---
---

# Chapter 5: Encrypted VPN Tunnel Manager

## 5.1 ML-KEM-768 Handshake Protocol — Detailed Implementation

The `TunnelManager` class in `network/tunnel.py` (439 lines) manages the complete connection lifecycle. The handshake is a **bidirectional 7-step protocol** implemented as separate server-side (`_handle_handshake_server`) and client-side (`_handle_handshake_client`) state machines:

**Server-side steps:**
1. Send `HANDSHAKE_INIT` (unencrypted): `[server_pub_key (1184B)] + [server_node_id (64B)]`
2. Receive client's `HANDSHAKE_INIT`: `[client_pub (1184B)] + [client_node_id (64B)] + [username]`
3. **Validate:** Assert `compute_node_id(client_pub) == client_node_id` (prevents key substitution attack)
4. Encapsulate: `server_ct, server_ss = kem.encapsulate(client_pub)` → generate `hkdf_salt = os.urandom(32)`
5. Send `HANDSHAKE_ACK` (unencrypted): `[server_node_id] + [server_ct (1088B)] + [hkdf_salt (32B)]`
6. Receive `HANDSHAKE_KEM`: `[client_ct (1088B)]`; decapsulate: `client_ss = kem.decapsulate(client_ct, server_priv)`
7. Both derive: `session_secret = XOR(server_ss, client_ss)` → `aes_key, hmac_key = HKDF(session_secret, salt)`
8. Send `HANDSHAKE_COMPLETE` (AES-GCM encrypted): payload = `SHA3-256(aes_key)` (key fingerprint)
9. Receive and verify client's `HANDSHAKE_COMPLETE` — keys must match on both sides

The bidirectional key verification (steps 8-9) ensures both parties derive **identical session keys** before any data is exchanged. Discrepancy aborts the connection immediately.

**Table 5.1: Protocol Packet Type Constants**

| Constant | Hex | Description |
|---|---|---|
| `HANDSHAKE_INIT` | `0x01` | Client/Server exchange public keys and Node IDs |
| `HANDSHAKE_KEM` | `0x02` | Client sends its ML-KEM ciphertext |
| `HANDSHAKE_ACK` | `0x03` | Server sends its ciphertext + HKDF salt |
| `HANDSHAKE_COMPLETE` | `0x04` | Bidirectional key verification — tunnel is active |
| `MESSAGE` | `0x05` | Encrypted text message payload |
| `FILE_HEADER` | `0x06` | File transfer announcement metadata |
| `FILE_CHUNK` | `0x07` | One 1 MB encrypted file chunk |
| `FILE_ACK` | `0x08` | Transfer complete / integrity verification result |
| `BLOCKCHAIN_SYNC` | `0x09` | Full ledger synchronization JSON payload |
| `CONTROL` | `0x0A` | Control signals (KICK, DISCONNECT, etc.) |
| `PING` | `0x0B` | Heartbeat ping |
| `PONG` | `0x0C` | Heartbeat pong response |
| `CLIENT_LIST` | `0x0D` | Updated peer list broadcast |
| `KEY_ROTATE` | `0x0E` | Trigger ML-KEM key rotation |

## 5.2 Packet Routing Engine

The `_receive_loop()` and routing callbacks implement a complete unicast/broadcast routing engine at the server:

| Routing Mode | Condition | Behaviour |
|---|---|---|
| **Unicast** | Specific destination Node ID | Decrypt, re-encrypt with destination's AES key, `tunnel.send(dest_id, ...)` |
| **Broadcast** | `destination_node_id == BROADCAST_NODE_ID` | Send to all connected nodes excluding sender |
| **Server-Bound** | Destination = server's own Node ID | Process locally (admin commands, chain sync) |
| **Unknown** | Node ID not in routing table | Return `CONTROL(DESTINATION_NOT_FOUND)` error to sender |

Each client connection has a **dedicated `threading.Lock()` (`send_lock`)** preventing concurrent writes from multiple routing threads to the same socket — which would otherwise corrupt the binary packet framing.

**Table 5.2: Protocol Error Codes**

| Error Code | Hex | Condition |
|---|---|---|
| `SUCCESS` | `0x00` | Operation completed successfully |
| `HANDSHAKE_FAILED` | `0x01` | ML-KEM handshake validation error |
| `CHAIN_INVALID` | `0x02` | Blockchain integrity verification failed |
| `AUTH_TAG_INVALID` | `0x03` | AES-GCM tag failed — packet tampered |
| `NODE_NOT_FOUND` | `0x04` | Destination Node ID not in routing table |
| `TRANSFER_INTEGRITY_FAIL` | `0x05` | SHA3-256 hash mismatch on received file |
| `MAX_CLIENTS_REACHED` | `0x06` | Server at configured capacity (default: 50) |
| `DUPLICATE_NODE` | `0x07` | Node ID already registered this session |
| `KICKED` | `0x0C` | Client forcibly disconnected by admin |

## 5.3 Heartbeat and Connection Management

The `_heartbeat_loop` daemon thread fires every **30 seconds** (configurable), sending `PING` to all connected clients. If no `PONG` arrives within **10 seconds**, the socket is forcibly closed and `_handle_disconnect()` is triggered:

```python
def _heartbeat_loop(self):
    while self._running:
        time.sleep(interval)  # 30s
        now = time.time()
        for nid, client in clients_to_check:
            if now - client['last_seen'] > interval + timeout:
                client['socket'].close()  # Force disconnect
            else:
                self.send(nid, PacketType.PING, b'')
```

On any disconnect (graceful or forced):
1. Client entry removed from `self._clients` routing table.
2. Socket cleanly closed.
3. `on_client_disconnect` callback fires → updates `shared_state` → broadcasts refreshed `CLIENT_LIST` to remaining nodes.

---
---

# Chapter 6: Secure Messaging Engine

## 6.1 Message Lifecycle

The `MessagingEngine` in `network/messaging.py` handles the full lifecycle of a secure message transparently on top of the AES-256-GCM tunnel:

**Sending (`send_message()`):**
1. A UUID4 `message_id` is generated; current Unix timestamp captured.
2. A JSON envelope is constructed and UTF-8 encoded:
   ```json
   {
     "message_id": "uuid4-string",
     "sender_node_id": "64-char-sha3-256-hex",
     "sender_username": "Harsh",
     "destination_node_id": "64-char-sha3-256-hex",
     "content": "Hello, quantum-safe world!",
     "timestamp": 1744590000.0
   }
   ```
3. The JSON bytes are passed to `tunnel_manager.send(dest, PacketType.MESSAGE, payload)`.
4. `TunnelManager` applies `build_packet()` — wrapping in AES-GCM. The messaging layer operates on plaintext only.
5. On successful send, the message is persisted in SQLite with `direction='SENT'`.

**Receiving (`handle_received_message()`):**
1. `TunnelManager._receive_loop()` decrypts the packet (AES-GCM tag verified automatically — tampered packets raise `AuthenticationError` and are silently dropped).
2. Decrypted JSON is parsed; persisted with `direction='RECEIVED'`; added to `shared_state.messages` for the dashboard chat panel.

## 6.2 SQLite Message Persistence

```sql
CREATE TABLE IF NOT EXISTS messages (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    message_id          TEXT UNIQUE NOT NULL,  -- prevents duplicate storage
    sender_node_id      TEXT NOT NULL,
    sender_username     TEXT NOT NULL,
    direction           TEXT NOT NULL,         -- 'SENT' or 'RECEIVED'
    content             TEXT NOT NULL,
    destination_node_id TEXT NOT NULL,
    timestamp           REAL NOT NULL,
    created_at          DATETIME DEFAULT CURRENT_TIMESTAMP
)
```

The `UNIQUE` constraint on `message_id` prevents duplicate storage in retransmission scenarios. Messages are retrieved via `get_history(limit=100)` in chronological order and displayed in the Streamlit chat panel with `@st.fragment(run_every=2)` auto-refresh.

---
---

# Chapter 7: Secure File Transfer Engine

## 7.1 Chunked Transfer Architecture

The `FileTransferEngine` in `network/file_transfer.py` is designed for memory-safe, high-throughput transfer of arbitrarily large files:

**Key Design Decisions:**

| Design Choice | Implementation | Rationale |
|---|---|---|
| **Thread Pool** | `ThreadPoolExecutor(max_workers=4)` | Concurrent transfers — each `(file, destination)` pair in its own thread |
| **1 MB Chunks** | `CHUNK_SIZE = 1,048,576` bytes | Prevents memory exhaustion; allows parallel processing |
| **Disk-Based Buffer** | Write chunks directly to `.part` temp file at byte offset | Eliminates in-memory reassembly for multi-GB files |
| **Atomic Rename** | `os.replace(temp_path, save_path)` | No partial files visible to user on completion |

**Table 7.1: File Transfer Packet Types and Payloads**

| Packet | Type Byte | Payload |
|---|---|---|
| `FILE_HEADER` | `0x06` | JSON: `{transfer_id, filename, total_size, total_chunks, sha3_hash, destination_node_id}` |
| `FILE_CHUNK` | `0x07` | Binary: `[36B: transfer_id] + [8B: chunk_idx uint64 big-endian] + [≤1MB: chunk_data]` |
| `FILE_ACK` | `0x08` | JSON: `{transfer_id, success: bool, error: str}` |

The `ChunkBuffer.add_chunk()` method writes directly to the `.part` file at the correct byte offset using `f.seek(index * CHUNK_SIZE)`, supporting **out-of-order chunk arrival** without any in-memory reassembly buffer.

## 7.2 SHA3-256 Integrity Verification

Before transmission, the **entire file** is hashed in streaming fashion (avoids loading into memory):
```python
sha3 = hashlib.sha3_256()
with open(path, 'rb') as f:
    while chunk := f.read(CHUNK_SIZE):
        sha3.update(chunk)
file_hash = sha3.hexdigest()  # Sent in protected FILE_HEADER
```

After reassembly, `ChunkBuffer.finalize()` re-hashes the received file and compares:
```python
if actual_hash == self.expected_hash:
    os.replace(self.temp_path, self.save_path)  # Atomic: file is good
    return True, "SUCCESS", metadata
else:
    self.temp_path.unlink()    # Delete corrupted/tampered file
    return False, "INTEGRITY_FAILURE", metadata
```

This mechanism detects **both accidental corruption** (network errors, disk issues) and **deliberate tampering** (a man-in-the-middle modifying chunk payloads). On failure, the file is deleted and a `FILE_ACK(INTEGRITY_FAILURE)` is sent to the original sender.

---
---

# Chapter 8: Real-Time Network Monitoring

The `NetworkStatsCollector` in `monitor/stats.py` provides continuous visibility into network health using a **60-second rolling window** stored in `collections.deque(maxlen=60)`.

**Architecture:** A daemon thread `_run_ticks()` fires every 1 second:
1. Atomically harvests and resets `_tick_sent`/`_tick_recv` counters (bytes since last tick).
2. Appends sample: `{'timestamp', 'upload_bps', 'download_bps'}` to the rolling deque.
3. Invokes `shared_state.update_bandwidth()` callback for GUI display.

**Metrics Collected:**

| Metric | Source Call | Description |
|---|---|---|
| Upload Speed (bps) | `record_bytes('send', n)` | Called by `TunnelManager.send()` on every outbound packet |
| Download Speed (bps) | `record_bytes('recv', n)` | Called by `_receive_loop()` on every inbound packet |
| Total Bytes Sent | `get_totals()['total_sent']` | Cumulative since session start |
| Total Bytes Received | `get_totals()['total_received']` | Cumulative since session start |
| Total Packets | `get_totals()['total_packets']` | For packet density / anomaly detection |
| RTT Latency (ms) | `measure_latency(node_id, tunnel)` | PING/PONG round-trip time via `threading.Event` |
| Session Duration | `get_totals()['session_duration']` | `time.time() - session_start` |

**Latency Measurement:**
```python
def measure_latency(self, node_id, tunnel_manager) -> float:
    event = threading.Event()
    def on_pong(nid, _): event.set()
    tunnel_manager.on_pong = on_pong
    start = time.time()
    tunnel_manager.send(node_id, PacketType.PING, b'')
    if event.wait(timeout=5.0):
        return (time.time() - start) * 1000.0
    return -1.0  # Timeout
```

These metrics feed **Plotly Scatter charts** in the Streamlit dashboards, updated every 2 seconds via `@st.fragment(run_every=2)`, providing a live animated view. Traffic spikes in the charts directly correlate with file transfer events, enabling immediate visual diagnosis of network activity.

---
---

# Chapter 9: Graphical User Interface — Streamlit Dashboards

## 9.1 Server Dashboard (`gui/server_dashboard.py`)

The server dashboard provides a comprehensive network management interface with four primary navigation pages:

**Home / Overview Page:**
- Four metric cards: **Connected Clients**, **Total Bytes Transferred**, **Blockchain Block Count**, **Chain Integrity Status** (color-coded ✅/❌).
- Real-time Plotly Scatter chart: Upload/Download bps over the last 60 seconds.
- Client Exchange Monitor: Live log of all inter-node packets routed (sender, destination, type, size, content snippet).
- Alert/Event Log: Last 50 timestamped security events.

**Clients Management Page:**
- Full-width connected clients table: Node ID (truncated), username, IP, connection duration, bytes sent/received.
- Admin **Kick Client** button per row — writes `KICK_CLIENT` command to `server_command_bridge`, which the server main loop processes by sending `CONTROL(KICK)` and force-closing the socket.

**Blockchain Audit Page:**
- Chain integrity badge + manual re-verify button.
- Full blockchain table: index, timestamp, Node ID (first 12 chars), type, key version, hash prefix (first 16 chars).
- Chain length and last block timestamp metrics.

**Analytics (Network Traffic) Page:**
- Full-session bandwidth Plotly chart.
- Per-client bandwidth breakdown.

## 9.2 Client Dashboard (`gui/client_dashboard.py`)

Seven navigation pages accessible via the sidebar:

**Table 9.1: AegisCrypt GUI Design System Colors**

| Element | Hex Color | Usage |
|---|---|---|
| Primary Background | `#0A0F1E` | Main page — deep navy / near-black |
| Card Background | `#111827` | Panel and card backgrounds |
| Accent Blue | `#00A8CC` | Buttons, active indicators, chart lines |
| Brand Navy | `#1A3C5E` | Headers, sidebar, border accents |
| Success Green | `#00E676` | Connected status, valid blockchain, transfer success |
| Warning Amber | `#FFC107` | Pending states, key rotation warnings |
| Error Red | `#FF5252` | Disconnected, failed transfers, tampered blockchain |
| Primary Text | `#E0E6F0` | Body text on dark backgrounds |
| Muted Text | `#7A8BA0` | Labels, timestamps, secondary text |
| Monospace Font | JetBrains Mono | Node IDs, hashes, key fingerprints |

**Home:** Connection status (CONNECTED/DISCONNECTED with CSS pulse animation), session duration, encryption badge "ML-KEM-768 + AES-256-GCM", blockchain integrity.

**Peers:** Live-updating list of all connected peers — username, Node ID (truncated to 16 chars), ONLINE badge.

**Messages:** Full chat interface with alignment-based chat bubbles (sent = right, received = left), destination selector (specific peer or Broadcast all), `@st.fragment(run_every=2)` auto-refresh.

**Files:** `st.file_uploader(accept_multiple_files=True)`, recipient multi-select dropdown, real-time progress bars with percentage, KB transferred, speed (KB/s), and SHA3-256 integrity verification badge per transfer.

**Blockchain:** Synchronized ledger view as Pandas DataFrame — identical fields to the server audit panel, confirming ledger replication.

**Security:** Active encryption algorithm panel, session start time, server Node ID, secure tunnel status.

**Monitor:** Real-time Plotly bandwidth chart (UL/DL KB/s), total bytes metric cards.

The dashboard uses a `shared_state` object serialized to `data/client_state.json` every second by the backend process. The Streamlit process reads it via `shared_state.load_sync()`. GUI commands are written to `data/client_commands.json` and polled by the backend main loop every 1 second.

---

> ***(End of Part 1 — Chapters 1 through 9)***
>
> *Part 2 continues with: Chapter 10 (System Simulation & Results with full dashboard screenshots), Chapter 11 (Security Analysis & Threat Model), Chapter 12 (Conclusion & Future Work), and References.*

---

*AegisCrypt Project Report — Part 1 of 2 | April 2026*
