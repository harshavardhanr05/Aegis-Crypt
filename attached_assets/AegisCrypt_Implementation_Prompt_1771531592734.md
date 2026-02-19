# AegisCrypt — Complete Implementation Prompt
## Quantum-Safe VPN with Blockchain-Based Key Management

---

> **How to use this document:** This is a complete, self-contained implementation specification for the AegisCrypt desktop application. Read every section before writing a single line of code. Every architectural decision, data format, algorithm, module interface, GUI layout, and configuration value is fully defined here. Do not deviate from specifications without strong technical justification. Build the entire system exactly as described.

---

## 0. PROJECT IDENTITY

**Application Name:** AegisCrypt
**Tagline:** Quantum-Safe VPN with Blockchain-Based Key Management
**Architecture:** Two separate desktop applications — a **Server App** and a **Client App** — that communicate over TCP sockets using an end-to-end encrypted, post-quantum secure protocol.
**Primary Language:** Python 3.10+
**GUI:** PyQt6 with pyqtgraph for real-time charts
**Target Platforms:** Windows 10/11 (64-bit) and macOS 12+ (x86_64 and Apple Silicon)

---

## 1. PROBLEM STATEMENT AND MOTIVATION

Current VPN protocols (OpenVPN, IPSec, WireGuard) rely entirely on classical asymmetric cryptography — RSA-2048 and ECDH — for key exchange. These algorithms are mathematically broken by Shor's Algorithm running on a sufficiently large quantum computer. NIST estimates a 20-million-qubit quantum computer could break RSA-2048 in approximately 8 hours. IBM's 1,121-qubit "Condor" processor (2023) is an early milestone on this trajectory.

The "Harvest Now, Decrypt Later" (HNDL) attack is active today: adversaries collect and store encrypted VPN traffic now, intending to decrypt it retroactively when quantum computers mature. This means any sensitive data transmitted over classical VPN today is already at risk.

Additionally, all existing VPN systems use Certificate Authorities (CAs) as the root of trust for key management. CAs are a single point of failure — compromised in the DigiNotar breach (2011), Comodo breach (2011), and others. They are vulnerable to coercion, insider attacks, and government compulsion.

**AegisCrypt solves both problems simultaneously:**
1. Replace all classical asymmetric cryptography with NIST FIPS 203 standardized ML-KEM-768 (formerly CRYSTALS-Kyber) for key exchange.
2. Replace Certificate Authorities with a decentralized, hash-chained blockchain ledger of node public keys — tamper-evident and verifiable by any node independently.

---

## 2. COMPLETE TECHNOLOGY STACK

### 2.1 Core Python Dependencies

Install all of these via pip. Every dependency must be cross-platform compatible.

```
oqs-python          # Python bindings for liboqs (Open Quantum Safe) — ML-KEM-768
cryptography        # PyCA cryptography — AES-256-GCM, HKDF, HMAC, PBKDF2
PyQt6               # GUI framework — cross-platform native widgets
pyqtgraph           # OpenGL-accelerated real-time plotting for bandwidth graphs
keyring             # OS keychain integration (Windows DPAPI, macOS Keychain)
pyinstaller         # Packaging into standalone executable (used at build time only)
```

**Standard library modules used (no install needed):**
```
socket, threading, asyncio, concurrent.futures, queue, hashlib, json,
sqlite3, struct, os, sys, pathlib, uuid, time, datetime, logging,
base64, copy, typing, dataclasses, enum, configparser
```

### 2.2 liboqs / oqs-python Notes

- `oqs-python` wraps the Open Quantum Safe `liboqs` C library.
- On import, use: `import oqs`
- Instantiate ML-KEM-768: `kem = oqs.KeyEncapsulation("ML-KEM-768")`
- Key generation: `public_key = kem.generate_keypair()` — returns public key bytes; private key is held internally in `kem` object.
- Encapsulation (client side): `ciphertext, shared_secret = kem.encap_secret(server_public_key_bytes)`
- Decapsulation (server side): `shared_secret = kem.decap_secret(ciphertext)`
- Always call `kem.free()` when done to release C memory.
- Key sizes: Public key = **1184 bytes**, Private key = **2400 bytes**, Ciphertext = **1088 bytes**, Shared secret = **32 bytes**.

### 2.3 PyQt6 + pyqtgraph Architecture Notes

- All network and crypto operations run in **background QThread** objects or Python threads.
- GUI updates happen exclusively via **Qt signals** emitted from background threads and connected to **slots** in the main thread.
- **Never** call any Qt widget method from a non-main thread directly.
- pyqtgraph plots use `pg.PlotWidget` embedded in Qt layouts. Use `pg.mkPen()` for styled lines.
- Use `QTimer` for periodic GUI refresh (e.g., every 100ms for graph updates).

---

## 3. PROJECT DIRECTORY STRUCTURE

Build the project with this exact directory layout. Do not deviate.

```
aegiscrypt/
├── shared/                          # Shared modules used by both server and client
│   ├── __init__.py
│   ├── ml_kem_engine.py             # ML-KEM-768 key operations + HKDF derivation
│   ├── blockchain.py                # Blockchain ledger — read/write (server), read-only (client)
│   ├── secure_channel.py            # AES-256-GCM packet encryption/decryption + anti-replay
│   ├── file_transfer.py             # File chunking, encryption, transfer management
│   ├── network_monitor.py           # Bandwidth sampling and statistics collection
│   ├── packet_format.py             # Packet structure constants, builder, parser
│   └── config.py                    # Configuration loader (aegiscrypt.config.toml)
│
├── server/                          # Server application
│   ├── __init__.py
│   ├── main.py                      # Server entry point — starts networking + GUI
│   ├── server_core.py               # Asyncio server: accept connections, route packets
│   ├── session_manager.py           # Track active client sessions and their state
│   ├── relay_engine.py              # Packet relay logic: unicast, multicast, broadcast
│   └── gui/
│       ├── __init__.py
│       ├── server_app.py            # QApplication setup for server
│       ├── main_window.py           # Server main window with sidebar navigation
│       ├── panels/
│       │   ├── overview_panel.py    # Home overview with live bandwidth graphs
│       │   ├── clients_panel.py     # Connected clients table and management
│       │   ├── transfers_panel.py   # Active file transfers across all clients
│       │   ├── messages_panel.py    # Message bus monitoring
│       │   ├── blockchain_panel.py  # Blockchain explorer with block list + verifier
│       │   ├── history_panel.py     # Historical bandwidth charts
│       │   └── settings_panel.py    # Server configuration UI
│       ├── widgets/
│       │   ├── realtime_graph.py    # Reusable rolling-window bandwidth line graph widget
│       │   ├── stat_card.py         # Summary statistic card widget
│       │   ├── status_badge.py      # Colored status badge (ACTIVE/REVOKED/ONLINE/etc.)
│       │   ├── progress_row.py      # File transfer progress row widget
│       │   └── blockchain_block_row.py # Single block display row widget
│       └── theme.py                 # Dark theme QSS stylesheet + color constants
│
├── client/                          # Client application
│   ├── __init__.py
│   ├── main.py                      # Client entry point — starts networking + GUI
│   ├── client_core.py               # Client networking: connect, handshake, maintain tunnel
│   ├── key_store.py                 # Private key persistence (OS keychain or encrypted file)
│   └── gui/
│       ├── __init__.py
│       ├── client_app.py            # QApplication setup for client
│       ├── main_window.py           # Client main window with sidebar navigation
│       ├── panels/
│       │   ├── home_panel.py        # Status, connection info, quick stats
│       │   ├── peers_panel.py       # Peer discovery grid from blockchain
│       │   ├── transfers_panel.py   # Outgoing/incoming file transfers
│       │   ├── messages_panel.py    # Encrypted chat UI
│       │   ├── stats_panel.py       # Personal network stats + graphs
│       │   └── settings_panel.py    # Client configuration UI
│       ├── widgets/
│       │   ├── realtime_graph.py    # Same reusable graph widget as server (can symlink or copy)
│       │   ├── quantum_shield.py    # Animated quantum-safe status indicator
│       │   ├── peer_card.py         # Peer grid card widget
│       │   ├── chat_bubble.py       # Message bubble widget
│       │   └── transfer_card.py     # Transfer progress card widget
│       └── theme.py                 # Shared dark theme (identical to server theme.py)
│
├── tests/
│   ├── test_ml_kem_engine.py
│   ├── test_blockchain.py
│   ├── test_secure_channel.py
│   ├── test_file_transfer.py
│   └── test_packet_format.py
│
├── aegiscrypt.config.toml           # Default configuration file
├── requirements.txt
└── README.md
```

---

## 4. CONFIGURATION SYSTEM (config.py + aegiscrypt.config.toml)

### 4.1 The TOML Config File

The file `aegiscrypt.config.toml` must be located in the same directory as the executable (or the project root during development). It is read once at startup.

```toml
[server]
port = 9000
max_connections = 100
buffer_timeout_seconds = 300
max_buffer_mb = 64
key_rotation_cron = "0 2 * * *"
blockchain_backup_count = 10
rate_limit_packets_per_second = 10000
network_mode = "open"              # "open" = auto-register unknown nodes; "closed" = reject them

[transfer]
chunk_size_bytes = 1048576         # 1 MB
max_concurrent_per_client = 10
resume_checkpoint_interval_seconds = 5

[crypto]
key_rotation_period_hours = 24
replay_window_seconds = 30

[network]
reconnect_initial_backoff_seconds = 2
reconnect_max_backoff_seconds = 60

[gui]
graph_update_hz = 10
graph_history_seconds = 60
theme = "dark"

[storage]
download_dir = ""                  # Empty = OS default Downloads/AegisCrypt/
message_db = "messages.db"
blockchain_db = "aegiscrypt_chain.db"
server_log = "aegiscrypt_server.log"
```

### 4.2 config.py

```python
# shared/config.py
# Loads aegiscrypt.config.toml using tomllib (Python 3.11+) or tomli (backport for 3.10).
# Exposes a global CONFIG dict-like object.
# All modules import config and access values as: config.get("server.port", default=9000)
# The config module must handle missing keys gracefully by returning the default value.
```

---

## 5. SHARED MODULE: ml_kem_engine.py

This is the cryptographic heart of AegisCrypt. Implement it with zero shortcuts.

### 5.1 Complete Public Interface

```python
# shared/ml_kem_engine.py

import oqs
import hashlib
import hmac
import os
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend

ML_KEM_VARIANT = "ML-KEM-768"
PUBLIC_KEY_SIZE  = 1184   # bytes
PRIVATE_KEY_SIZE = 2400   # bytes
CIPHERTEXT_SIZE  = 1088   # bytes
SHARED_SECRET_SIZE = 32   # bytes
SESSION_KEY_SIZE = 32     # bytes (AES-256)
HMAC_KEY_SIZE    = 32     # bytes


def generate_keypair() -> tuple[bytes, bytes]:
    """
    Generate a new ML-KEM-768 key pair.
    Returns: (public_key: bytes [1184 bytes], private_key: bytes [2400 bytes])
    The private key is extracted immediately and the oqs object freed.
    """
    kem = oqs.KeyEncapsulation(ML_KEM_VARIANT)
    public_key = kem.generate_keypair()
    private_key = kem.export_secret_key()
    kem.free()
    assert len(public_key) == PUBLIC_KEY_SIZE, f"Unexpected public key size: {len(public_key)}"
    assert len(private_key) == PRIVATE_KEY_SIZE, f"Unexpected private key size: {len(private_key)}"
    return public_key, private_key


def encapsulate(server_public_key: bytes) -> tuple[bytes, bytes]:
    """
    Client-side: Encapsulate a shared secret using the server's public key.
    Returns: (shared_secret: bytes [32 bytes], ciphertext: bytes [1088 bytes])
    Call this from the CLIENT during the handshake.
    """
    assert len(server_public_key) == PUBLIC_KEY_SIZE
    kem = oqs.KeyEncapsulation(ML_KEM_VARIANT)
    ciphertext, shared_secret = kem.encap_secret(server_public_key)
    kem.free()
    assert len(ciphertext) == CIPHERTEXT_SIZE
    assert len(shared_secret) == SHARED_SECRET_SIZE
    return shared_secret, ciphertext


def decapsulate(private_key: bytes, ciphertext: bytes) -> bytes:
    """
    Server-side: Recover the shared secret from the ciphertext using the private key.
    Returns: shared_secret: bytes [32 bytes]
    Call this from the SERVER during the handshake.
    """
    assert len(private_key) == PRIVATE_KEY_SIZE
    assert len(ciphertext) == CIPHERTEXT_SIZE
    kem = oqs.KeyEncapsulation(ML_KEM_VARIANT, secret_key=private_key)
    shared_secret = kem.decap_secret(ciphertext)
    kem.free()
    assert len(shared_secret) == SHARED_SECRET_SIZE
    return shared_secret


def derive_session_keys(
    shared_secret: bytes,
    local_node_id: str,
    remote_node_id: str
) -> tuple[bytes, bytes]:
    """
    Derive AES-256 session key and HMAC key from the ML-KEM shared secret using HKDF-SHA256.

    HKDF Parameters:
      Hash   : SHA-256
      IKM    : shared_secret (32 bytes)
      Salt   : SHA3-256(local_node_id_bytes + remote_node_id_bytes)  — 32 bytes
      Info   : b'aegiscrypt-session-v1'
      Length : 64 bytes

    The 64-byte output is split:
      aes_key  = output[0:32]   — 256-bit AES session key
      hmac_key = output[32:64]  — 256-bit HMAC key

    Returns: (aes_key: bytes [32], hmac_key: bytes [32])
    """
    salt_input = local_node_id.encode('utf-8') + remote_node_id.encode('utf-8')
    salt = hashlib.sha3_256(salt_input).digest()

    hkdf = HKDF(
        algorithm=hashes.SHA256(),
        length=64,
        salt=salt,
        info=b'aegiscrypt-session-v1',
        backend=default_backend()
    )
    derived = hkdf.derive(shared_secret)
    aes_key  = derived[0:32]
    hmac_key = derived[32:64]
    return aes_key, hmac_key
```

---

## 6. SHARED MODULE: packet_format.py

Every byte that crosses the network is a structured AegisCrypt packet. This module defines the format and provides builders/parsers.

### 6.1 Packet Binary Layout

```
Offset  Size    Field
------  ----    -----
0       4       MAGIC: fixed bytes 0xAE 0x61 0x53 0x43 (ASCII: 'AeSC')
4       1       VERSION: protocol version. Current = 0x01
5       1       PACKET_TYPE:
                  0x01 = DATA (raw network traffic)
                  0x02 = FILE_CHUNK
                  0x03 = MESSAGE
                  0x04 = CONTROL
                  0x05 = BLOCKCHAIN_SYNC
                  0x06 = HANDSHAKE
                  0x07 = REGISTRATION
                  0x08 = ACK
6       36      SRC_NODE_ID: UUID4 as ASCII string (e.g., "550e8400-e29b-41d4-a716-446655440000")
42      36      DST_NODE_ID: UUID4 as ASCII string (or 36 zeros for broadcast)
78      8       SEQUENCE_NUM: 64-bit unsigned big-endian integer
86      8       TIMESTAMP_MS: 64-bit unsigned big-endian integer (Unix epoch milliseconds)
94      12      NONCE: 12 random bytes for AES-GCM (never reused per session key)
106     4       PAYLOAD_LENGTH: 32-bit unsigned big-endian integer (length of ENCRYPTED_PAYLOAD)
110     N       ENCRYPTED_PAYLOAD: AES-256-GCM ciphertext of payload_length bytes
110+N   16      GCM_TAG: AES-256-GCM authentication tag
```

**Total header size (before encrypted payload and tag):** 110 bytes
**Total overhead per packet:** 110 + 16 = 126 bytes

**Additional Authenticated Data (AAD)** — authenticated but NOT encrypted, covers:
- Bytes 0–109 (entire fixed header including NONCE and PAYLOAD_LENGTH)
- This prevents modification of routing metadata.

### 6.2 Implementation

```python
# shared/packet_format.py

import struct
import os
import time
from enum import IntEnum

MAGIC = b'\xAE\x61\x53\x43'
CURRENT_VERSION = 0x01
HEADER_SIZE = 110    # bytes before encrypted payload
GCM_TAG_SIZE = 16   # bytes after encrypted payload
NODE_ID_SIZE = 36   # UUID4 string length

class PacketType(IntEnum):
    DATA            = 0x01
    FILE_CHUNK      = 0x02
    MESSAGE         = 0x03
    CONTROL         = 0x04
    BLOCKCHAIN_SYNC = 0x05
    HANDSHAKE       = 0x06
    REGISTRATION    = 0x07
    ACK             = 0x08

BROADCAST_NODE_ID = '0' * 36    # destination for broadcast packets
SERVER_DESIGNATOR = 'SERVER' + '0' * 30  # placeholder until server UUID known


def build_header(
    packet_type: PacketType,
    src_node_id: str,
    dst_node_id: str,
    sequence_num: int,
    payload_length: int,
    nonce: bytes
) -> bytes:
    """
    Build the 110-byte fixed header. Does not include payload or GCM tag.
    nonce must be exactly 12 bytes.
    """
    assert len(nonce) == 12
    assert len(src_node_id) == NODE_ID_SIZE
    assert len(dst_node_id) == NODE_ID_SIZE
    timestamp_ms = int(time.time() * 1000)
    header = (
        MAGIC
        + bytes([CURRENT_VERSION, int(packet_type)])
        + src_node_id.encode('ascii')
        + dst_node_id.encode('ascii')
        + struct.pack('>Q', sequence_num)      # 8-byte big-endian uint64
        + struct.pack('>Q', timestamp_ms)      # 8-byte big-endian uint64
        + nonce                                # 12 bytes
        + struct.pack('>I', payload_length)    # 4-byte big-endian uint32
    )
    assert len(header) == HEADER_SIZE
    return header


def parse_header(raw_bytes: bytes) -> dict:
    """
    Parse a 110-byte header into a dictionary.
    Raises ValueError if magic bytes or version are invalid.
    """
    if len(raw_bytes) < HEADER_SIZE:
        raise ValueError(f"Header too short: {len(raw_bytes)} bytes")
    if raw_bytes[0:4] != MAGIC:
        raise ValueError(f"Invalid magic bytes: {raw_bytes[0:4].hex()}")
    if raw_bytes[4] != CURRENT_VERSION:
        raise ValueError(f"Unsupported protocol version: {raw_bytes[4]}")
    return {
        'magic':          raw_bytes[0:4],
        'version':        raw_bytes[4],
        'packet_type':    PacketType(raw_bytes[5]),
        'src_node_id':    raw_bytes[6:42].decode('ascii'),
        'dst_node_id':    raw_bytes[42:78].decode('ascii'),
        'sequence_num':   struct.unpack('>Q', raw_bytes[78:86])[0],
        'timestamp_ms':   struct.unpack('>Q', raw_bytes[86:94])[0],
        'nonce':          raw_bytes[94:106],
        'payload_length': struct.unpack('>I', raw_bytes[106:110])[0],
    }


def fresh_nonce() -> bytes:
    """Generate a cryptographically random 12-byte nonce."""
    return os.urandom(12)
```

---

## 7. SHARED MODULE: secure_channel.py

Handles all AES-256-GCM encryption and decryption, plus anti-replay protection.

```python
# shared/secure_channel.py

import os
import time
import collections
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from shared.packet_format import (
    PacketType, build_header, parse_header, fresh_nonce,
    HEADER_SIZE, GCM_TAG_SIZE
)


class ReplayDetector:
    """
    Tracks seen sequence numbers within a sliding time window.
    Rejects packets with:
      - sequence_num already seen
      - timestamp_ms outside ±replay_window_seconds of current time
    """
    def __init__(self, window_seconds: int = 30, cache_size: int = 100_000):
        self.window_ms = window_seconds * 1000
        self.seen_sequences: set[int] = set()
        self.cache_size = cache_size

    def is_valid(self, sequence_num: int, timestamp_ms: int) -> bool:
        now_ms = int(time.time() * 1000)
        if abs(now_ms - timestamp_ms) > self.window_ms:
            return False
        if sequence_num in self.seen_sequences:
            return False
        self.seen_sequences.add(sequence_num)
        if len(self.seen_sequences) > self.cache_size:
            # Evict oldest half — simple approximation
            self.seen_sequences = set(list(self.seen_sequences)[self.cache_size // 2:])
        return True


class SecurityError(Exception):
    """Raised when a packet fails authentication or replay checks."""
    pass


def encrypt_packet(
    aes_key: bytes,
    payload: bytes,
    packet_type: PacketType,
    src_node_id: str,
    dst_node_id: str,
    sequence_num: int
) -> bytes:
    """
    Encrypt payload and return the complete wire-format packet.

    Process:
    1. Generate fresh 12-byte random nonce.
    2. Build 110-byte header (includes nonce and plaintext payload length).
    3. Use AES-256-GCM to encrypt payload with header as AAD.
       GCM returns: ciphertext (same length as payload) + 16-byte tag appended.
    4. Return: header + ciphertext + tag

    The GCM tag authenticates BOTH the header (AAD) and the payload.
    """
    nonce = fresh_nonce()
    header = build_header(packet_type, src_node_id, dst_node_id, sequence_num, len(payload), nonce)
    aesgcm = AESGCM(aes_key)
    # encrypt() returns ciphertext + tag concatenated (ciphertext len = payload len, tag = 16 bytes)
    ct_and_tag = aesgcm.encrypt(nonce, payload, header)   # AAD = header
    return header + ct_and_tag


def decrypt_packet(
    aes_key: bytes,
    raw_bytes: bytes,
    replay_detector: ReplayDetector | None = None
) -> tuple[dict, bytes]:
    """
    Parse, authenticate, and decrypt a raw wire-format packet.

    Process:
    1. Parse 110-byte header.
    2. If replay_detector provided, validate sequence_num and timestamp.
    3. Extract ciphertext (payload_length bytes) + tag (16 bytes).
    4. Use AES-256-GCM to decrypt with header as AAD.
       Raises SecurityError if authentication fails.
    5. Return (header_dict, plaintext_payload).
    """
    if len(raw_bytes) < HEADER_SIZE + GCM_TAG_SIZE:
        raise SecurityError("Packet too short to be valid")

    header = parse_header(raw_bytes[:HEADER_SIZE])
    payload_length = header['payload_length']
    expected_total = HEADER_SIZE + payload_length + GCM_TAG_SIZE

    if len(raw_bytes) != expected_total:
        raise SecurityError(
            f"Packet length mismatch: expected {expected_total}, got {len(raw_bytes)}"
        )

    if replay_detector is not None:
        if not replay_detector.is_valid(header['sequence_num'], header['timestamp_ms']):
            raise SecurityError(f"Replay attack detected: seq={header['sequence_num']}")

    ct_and_tag = raw_bytes[HEADER_SIZE:]  # ciphertext + 16-byte tag
    nonce = header['nonce']
    header_bytes = raw_bytes[:HEADER_SIZE]  # AAD

    aesgcm = AESGCM(aes_key)
    try:
        plaintext = aesgcm.decrypt(nonce, ct_and_tag, header_bytes)
    except Exception:
        raise SecurityError("AES-GCM authentication failed — packet tampered or corrupted")

    return header, plaintext


def read_exact_packet(sock) -> bytes:
    """
    Read exactly one AegisCrypt packet from a blocking socket.
    First reads the 110-byte header to determine payload_length,
    then reads exactly payload_length + 16 more bytes.
    Returns the complete raw packet bytes.
    Raises ConnectionError on socket close or error.
    """
    header_bytes = _recv_exact(sock, HEADER_SIZE)
    import struct
    payload_length = struct.unpack('>I', header_bytes[106:110])[0]
    rest = _recv_exact(sock, payload_length + GCM_TAG_SIZE)
    return header_bytes + rest


def _recv_exact(sock, n: int) -> bytes:
    """Read exactly n bytes from socket. Raises ConnectionError on failure."""
    data = b''
    while len(data) < n:
        chunk = sock.recv(n - len(data))
        if not chunk:
            raise ConnectionError("Socket closed unexpectedly")
        data += chunk
    return data
```

---

## 8. SHARED MODULE: blockchain.py

This is the most architecturally critical module. Read every line of this specification before implementing.

### 8.1 Design Principles

- The blockchain is a **server-authoritative, hash-chained ledger** of ML-KEM-768 public keys.
- It replaces Certificate Authorities entirely.
- The **server** has **read-write** access.
- **Clients** have **read-only** access to a locally synchronized copy.
- Tamper evidence is mathematical: modifying any block invalidates all subsequent block hashes.
- **No block is ever modified after creation.** Status changes are expressed as new REVOCATION blocks.

### 8.2 Block Structure (All Fields)

Every block is a Python dictionary with exactly these keys:

```python
{
    "block_index":              int,        # Sequential: 0, 1, 2, ... Never gaps.
    "block_type":               str,        # "REGISTRATION" or "REVOCATION"
    "node_id":                  str,        # UUID4 string (36 chars)
    "node_type":                str,        # "SERVER" or "CLIENT"
    "public_key":               str,        # Base64-encoded ML-KEM-768 public key (1184 raw bytes → ~1580 Base64 chars)
    "public_key_hash":          str,        # SHA3-256 hex digest of raw public key bytes (64 hex chars)
    "registration_timestamp":   str,        # ISO 8601 UTC string e.g. "2024-01-15T14:30:00.123456Z"
    "ip_address":               str,        # IPv4 or IPv6 address of node at registration time
    "prev_hash":                str,        # SHA3-256 hash of previous block's canonical JSON (64 hex chars)
    "block_hash":               str,        # SHA3-256 hash of this block's canonical JSON excluding this field (64 hex chars)
    "key_version":              int,        # Starts at 1, increments on each rotation for this node_id
    "status":                   str,        # "ACTIVE" or "REVOKED"
    # REVOCATION blocks also include:
    "target_block_index":       int | None, # For REVOCATION blocks: index of the block being revoked
}
```

### 8.3 Canonical JSON Hashing (Critical — Must Be Byte-Exact)

The hash of any block must be perfectly reproducible on any platform. Use this exact procedure:

```python
import hashlib, json

def compute_block_hash(block: dict) -> str:
    """
    Compute SHA3-256 hash of a block.
    EXCLUDES the 'block_hash' field itself from the computation.
    All other fields included.
    """
    block_data = {k: v for k, v in block.items() if k != 'block_hash'}
    # sort_keys=True: ensures identical field ordering on all Python versions
    # separators=(',', ':'): no whitespace → byte-exact across platforms
    # ensure_ascii=True: no Unicode escaping differences
    canonical_json = json.dumps(block_data, sort_keys=True, separators=(',', ':'), ensure_ascii=True)
    return hashlib.sha3_256(canonical_json.encode('utf-8')).hexdigest()
```

### 8.4 Genesis Block

The genesis block (block_index=0) is always the Server's own registration block. It is created once, on first server launch.

```python
GENESIS_PREV_HASH = '0' * 64   # 64 zero characters — the chain anchor
```

The genesis block's `block_hash` is the **root of trust** for the entire network. On first client connection, the server must transmit this genesis hash separately, and clients must store it permanently to verify future chain syncs against it.

### 8.5 SQLite Schema

```sql
-- Table: blockchain
CREATE TABLE IF NOT EXISTS blockchain (
    block_index             INTEGER PRIMARY KEY,
    block_type              TEXT NOT NULL DEFAULT 'REGISTRATION',
    node_id                 TEXT NOT NULL,
    node_type               TEXT NOT NULL,
    public_key              TEXT NOT NULL,
    public_key_hash         TEXT NOT NULL,
    registration_timestamp  TEXT NOT NULL,
    ip_address              TEXT NOT NULL,
    prev_hash               TEXT NOT NULL,
    block_hash              TEXT NOT NULL UNIQUE,
    key_version             INTEGER NOT NULL DEFAULT 1,
    status                  TEXT NOT NULL DEFAULT 'ACTIVE',
    target_block_index      INTEGER DEFAULT NULL
);

-- Indexes for fast lookups
CREATE INDEX IF NOT EXISTS idx_node_id    ON blockchain(node_id);
CREATE INDEX IF NOT EXISTS idx_status     ON blockchain(status);
CREATE INDEX IF NOT EXISTS idx_block_hash ON blockchain(block_hash);
CREATE INDEX IF NOT EXISTS idx_node_type  ON blockchain(node_type);
```

Enable WAL mode on every connection: `conn.execute("PRAGMA journal_mode=WAL")`

### 8.6 Blockchain Class Interface

```python
# shared/blockchain.py

class Blockchain:
    """
    Manages the AegisCrypt hash-chained key directory.

    Usage:
      server = Blockchain(db_path, writable=True)
      client = Blockchain(db_path, writable=False)
    """

    def __init__(self, db_path: str, writable: bool = False):
        """Open or create the SQLite blockchain database."""
        ...

    # ── WRITE operations (server only) ──────────────────────────────────

    def initialize_chain(
        self,
        server_node_id: str,
        server_public_key: bytes,
        server_ip: str
    ) -> dict:
        """
        Create the genesis block (block_index=0) for the server node.
        Called ONCE on first server launch.
        Raises RuntimeError if chain already has blocks.
        Returns the genesis block dict.
        """
        ...

    def register_node(
        self,
        node_id: str,
        node_type: str,          # "CLIENT"
        public_key: bytes,       # 1184 raw bytes
        ip_address: str
    ) -> dict:
        """
        Append a new REGISTRATION block for a new node.
        Validates: node_id is UUID4 format, public_key is 1184 bytes, ip_address format.
        Returns the new block dict.
        """
        ...

    def rotate_key(
        self,
        node_id: str,
        new_public_key: bytes    # 1184 raw bytes
    ) -> tuple[dict, dict]:
        """
        Key rotation:
        1. Append a REVOCATION block pointing to the current ACTIVE block for node_id.
        2. Append a new REGISTRATION block with key_version incremented and status=ACTIVE.
        Returns (revocation_block, new_registration_block).
        """
        ...

    # ── READ operations (server and client) ─────────────────────────────

    def get_public_key(self, node_id: str) -> bytes | None:
        """
        Retrieve the raw public key bytes for the currently ACTIVE registration of node_id.
        Returns None if node_id not found or all keys revoked.
        """
        ...

    def get_all_active_nodes(self) -> list[dict]:
        """
        Return list of all nodes with at least one ACTIVE key.
        Each entry: {node_id, node_type, ip_address, registration_timestamp, key_version, public_key_hash}
        """
        ...

    def get_block_count(self) -> int:
        """Return total number of blocks in the chain."""
        ...

    def get_block(self, block_index: int) -> dict | None:
        """Retrieve a single block by index. Returns None if not found."""
        ...

    def get_all_blocks(self) -> list[dict]:
        """Return all blocks ordered by block_index ascending. Used for full chain serialization."""
        ...

    def get_head_hash(self) -> str:
        """Return the block_hash of the highest block_index block. Returns GENESIS_PREV_HASH if empty."""
        ...

    # ── VERIFICATION ────────────────────────────────────────────────────

    def verify_chain(self) -> tuple[bool, dict]:
        """
        Validate the entire blockchain.

        Algorithm:
        1. Load all blocks ordered by block_index.
        2. Verify block_index values are sequential (no gaps).
        3. Block 0: verify prev_hash == '0' * 64.
        4. Block i > 0: recompute prev block's hash and verify it equals blocks[i].prev_hash.
        5. Every block: recompute block_hash and verify it matches stored block_hash.

        Returns:
          (True, {}) if chain is valid.
          (False, {'first_compromised_index': int, 'reason': str}) if invalid.
        """
        ...

    # ── SERIALIZATION ───────────────────────────────────────────────────

    def serialize_chain(self) -> str:
        """
        Serialize entire chain to a JSON string for transmission to clients.
        The JSON is a list of block dicts ordered by block_index.
        """
        ...

    def load_chain_from_json(self, chain_json: str) -> tuple[bool, dict]:
        """
        CLIENT-SIDE ONLY. Replace local chain with chain received from server.
        MUST call verify_chain() on the loaded data BEFORE committing to SQLite.
        If verification fails, do NOT update local SQLite. Return (False, error_info).
        Also check that genesis block_hash matches the stored genesis hash (if we have one).
        Returns (True, {}) on success.
        """
        ...

    # ── BACKUP ──────────────────────────────────────────────────────────

    def backup(self, backup_dir: str, max_backups: int = 10) -> str:
        """
        Copy the blockchain SQLite file to backup_dir with a timestamp suffix.
        Rotate: keep only the most recent max_backups files.
        Returns path of the backup file created.
        """
        ...
```

---

## 9. SHARED MODULE: file_transfer.py

Handles chunked, concurrent, encrypted file transfers with integrity verification.

### 9.1 Chunk Header Structure

Before encrypting a chunk, build a chunk header dictionary. This dictionary is JSON-serialized, UTF-8 encoded, then prepended to the raw chunk bytes. The entire (chunk_header_json + b'\x00' + chunk_data) is the PAYLOAD field of the packet passed to `encrypt_packet()`.

```python
chunk_header = {
    "transfer_id":    str,   # UUID4 — unique for this entire file transfer
    "chunk_index":    int,   # 0-based index of this chunk
    "total_chunks":   int,   # Total number of chunks
    "file_name":      str,   # Original filename including extension (UTF-8)
    "file_size_bytes": int,  # Total original file size in bytes
    "file_sha3_hash": str,   # SHA3-256 hex of entire original file (pre-chunking)
    "chunk_sha3_hash": str,  # SHA3-256 hex of this specific chunk's raw bytes
    "is_final_chunk": bool,  # True if chunk_index == total_chunks - 1
    "mime_type":      str,   # MIME type string (use mimetypes.guess_type())
}
```

**Wire format for FILE_CHUNK payload:**
```
[4 bytes: uint32 big-endian header_json_length]
[header_json_length bytes: UTF-8 JSON of chunk_header]
[remaining bytes: raw chunk data]
```

### 9.2 File Transfer Architecture

```python
# shared/file_transfer.py

import os, hashlib, json, struct, uuid, time, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from dataclasses import dataclass, field
from enum import Enum


class TransferState(Enum):
    PENDING   = "PENDING"
    ACTIVE    = "ACTIVE"
    PAUSED    = "PAUSED"
    COMPLETE  = "COMPLETE"
    FAILED    = "FAILED"
    CANCELLED = "CANCELLED"


@dataclass
class TransferStatus:
    transfer_id:       str
    state:             TransferState
    file_name:         str
    file_size_bytes:   int
    bytes_transferred: int
    total_chunks:      int
    chunks_done:       int
    speed_bps:         float       # current transfer speed in bytes/sec
    eta_seconds:       float       # estimated time remaining
    error_message:     str = ""


class FileTransferManager:
    """
    Manages all outgoing and incoming file transfers.
    Thread-safe. All public methods can be called from any thread.
    """

    CHUNK_SIZE = 1_048_576   # 1 MB — configurable via config

    def __init__(self, send_packet_fn, download_dir: str, max_workers: int = 8):
        """
        send_packet_fn: callable(payload: bytes, packet_type, dst_node_id) → None
                        This is how the manager sends encrypted packets through the tunnel.
        download_dir: where received files are saved.
        max_workers: number of parallel encryption worker threads.
        """
        self._send_packet_fn = send_packet_fn
        self._download_dir = Path(download_dir)
        self._download_dir.mkdir(parents=True, exist_ok=True)
        self._executor = ThreadPoolExecutor(max_workers=max_workers)
        self._outgoing: dict[str, dict] = {}    # transfer_id → state
        self._incoming: dict[str, dict] = {}    # transfer_id → reassembly buffer
        self._lock = threading.Lock()

    def initiate_transfer(
        self,
        file_path: str,
        destination_node_ids: list[str],  # Can be multiple destinations
        src_node_id: str
    ) -> list[str]:
        """
        Start file transfer to one or more destinations.
        Non-blocking: spawns background threads and returns immediately.
        Returns list of transfer_ids (one per destination).
        """
        ...

    def receive_chunk(self, raw_chunk_payload: bytes, src_node_id: str) -> None:
        """
        Process an incoming FILE_CHUNK payload (already decrypted by secure_channel).
        Parse chunk header, add to reassembly buffer.
        On final chunk: verify SHA3-256 of reassembled file vs file_sha3_hash.
        Save to download_dir on success. Notify UI via callback.
        Thread-safe.
        """
        ...

    def get_status(self, transfer_id: str) -> TransferStatus | None:
        """Return current TransferStatus for a given transfer_id."""
        ...

    def get_all_active_statuses(self) -> list[TransferStatus]:
        """Return status of all active (not yet complete or failed) transfers."""
        ...

    def pause_transfer(self, transfer_id: str) -> None:
        """Pause an outgoing transfer."""
        ...

    def resume_transfer(self, transfer_id: str) -> None:
        """Resume a paused outgoing transfer from last acknowledged chunk."""
        ...

    def cancel_transfer(self, transfer_id: str) -> None:
        """Cancel and clean up a transfer (in or out)."""
        ...

    def set_progress_callback(self, callback) -> None:
        """
        Register a callback function called on every chunk completion.
        Signature: callback(transfer_status: TransferStatus) → None
        Called from worker threads — must be thread-safe.
        """
        ...

    @staticmethod
    def compute_file_hash(file_path: str) -> str:
        """
        Compute SHA3-256 of entire file using streaming reads (1 MB at a time).
        Never loads entire file into memory.
        Returns 64-char hex string.
        """
        h = hashlib.sha3_256()
        with open(file_path, 'rb') as f:
            while True:
                chunk = f.read(1_048_576)
                if not chunk:
                    break
                h.update(chunk)
        return h.hexdigest()

    @staticmethod
    def count_chunks(file_size_bytes: int, chunk_size: int = 1_048_576) -> int:
        """Return number of chunks needed to transfer a file of given size."""
        return max(1, (file_size_bytes + chunk_size - 1) // chunk_size)
```

---

## 10. SHARED MODULE: network_monitor.py

```python
# shared/network_monitor.py

import time
import threading
from collections import deque
from dataclasses import dataclass


@dataclass
class BandwidthSample:
    timestamp: float    # Unix epoch seconds
    upload_bps: float   # bytes per second
    download_bps: float # bytes per second


@dataclass
class SessionTotals:
    bytes_uploaded:    int
    bytes_downloaded:  int
    files_sent:        int
    files_received:    int
    messages_sent:     int
    session_start:     float    # Unix epoch
    active_connections: int


class NetworkMonitor:
    """
    Samples and records per-direction bandwidth at configurable intervals.
    Thread-safe. All methods can be called from any thread.

    Usage:
        monitor = NetworkMonitor(interval_ms=100)
        monitor.start()
        # When a packet is sent/received, call:
        monitor.record_upload(bytes_count)
        monitor.record_download(bytes_count)
        # For GUI:
        stats = monitor.get_realtime_stats()
        history = monitor.get_history(seconds=60)
    """

    def __init__(self, interval_ms: int = 100, history_seconds: int = 3600):
        self._interval_ms = interval_ms
        self._max_samples = int(history_seconds * (1000 / interval_ms))
        self._samples: deque[BandwidthSample] = deque(maxlen=self._max_samples)
        self._upload_bytes_this_interval = 0
        self._download_bytes_this_interval = 0
        self._lock = threading.Lock()
        self._totals = SessionTotals(0, 0, 0, 0, 0, time.time(), 0)
        self._thread: threading.Thread | None = None
        self._running = False

    def start(self):
        """Start background sampling thread."""
        ...

    def stop(self):
        """Stop background sampling thread."""
        ...

    def record_upload(self, bytes_count: int):
        """Call this every time bytes are sent. Thread-safe."""
        ...

    def record_download(self, bytes_count: int):
        """Call this every time bytes are received. Thread-safe."""
        ...

    def record_file_sent(self): ...
    def record_file_received(self): ...
    def record_message_sent(self): ...
    def set_active_connections(self, count: int): ...

    def get_realtime_stats(self) -> BandwidthSample:
        """Return the most recent bandwidth sample."""
        ...

    def get_history(self, seconds: int) -> list[BandwidthSample]:
        """Return samples from the last `seconds` seconds, ordered oldest-first."""
        ...

    def get_session_totals(self) -> SessionTotals:
        """Return cumulative session statistics."""
        ...
```

---

## 11. SERVER: server_core.py

This is the central nervous system of the server. It manages all TCP connections, dispatches packets, and orchestrates the handshake.

### 11.1 Architecture

Use Python's `threading` module (one thread per client) rather than asyncio for simplicity and cross-platform compatibility. Each connected client gets:
- A **reader thread** that calls `read_exact_packet()` in a blocking loop.
- A **send queue** (`queue.Queue`) for outbound packets.
- A **writer thread** that drains the send queue and writes to the socket.

### 11.2 Handshake Protocol (Step-by-Step)

When a new client connects, the server runs this handshake sequence before the tunnel is established:

```
STEP 1: Server sends HELLO packet (unencrypted, PacketType.HANDSHAKE)
        Payload JSON: {
            "server_node_id": "<server UUID>",
            "server_public_key": "<Base64 encoded ML-KEM public key>",
            "blockchain_genesis_hash": "<64-char hex genesis block hash>",
            "protocol_version": "1.0"
        }

STEP 2: Client sends REGISTRATION packet (unencrypted, PacketType.REGISTRATION)
        Payload JSON: {
            "client_node_id": "<client UUID>",
            "client_public_key": "<Base64 encoded ML-KEM public key>",
            "client_ip": "<client's IP address>"
        }
        Server looks up client_node_id in blockchain.
        If not found AND network_mode=="open": register client in blockchain.
        If not found AND network_mode=="closed": send ERROR and close connection.

STEP 3: Client sends HANDSHAKE packet (unencrypted, PacketType.HANDSHAKE)
        Payload: raw ML-KEM ciphertext bytes (1088 bytes, no JSON wrapping)
        Server runs: shared_secret = decapsulate(server_private_key, ciphertext)
        Server derives: aes_key, hmac_key = derive_session_keys(shared_secret, server_node_id, client_node_id)

STEP 4: Server sends ACK packet (NOW ENCRYPTED with derived aes_key, PacketType.ACK)
        Payload JSON: {
            "status": "TUNNEL_ACTIVE",
            "session_established_at": "<ISO 8601 timestamp>",
            "ml_kem_variant": "ML-KEM-768",
            "aes_variant": "AES-256-GCM"
        }
        If client can decrypt this ACK, handshake is complete.

STEP 5: Server sends BLOCKCHAIN_SYNC packet (encrypted, PacketType.BLOCKCHAIN_SYNC)
        Payload: blockchain.serialize_chain() encoded as UTF-8 bytes.

From this point forward, all communication is encrypted.
```

### 11.3 Session Context

For each connected client, maintain a session object:

```python
@dataclass
class ClientSession:
    node_id:          str
    socket:           socket.socket
    ip_address:       str
    connected_at:     float           # Unix epoch
    aes_key:          bytes           # 32 bytes — AES-256 session key
    hmac_key:         bytes           # 32 bytes — HMAC key
    sequence_num:     int             # Monotonically increasing, starts at 0
    replay_detector:  ReplayDetector
    send_queue:       queue.Queue
    bytes_sent:       int
    bytes_received:   int
    active_transfers: int
    is_alive:         bool
```

### 11.4 Packet Routing Logic

When the server receives a packet from Client A destined for Client B:
1. Look up Client B in the session table by `dst_node_id`.
2. If Client B is connected: enqueue the raw (still encrypted) packet bytes into Client B's send_queue. The server never decrypts FILE_CHUNK or MESSAGE payloads.
3. If Client B is not connected: buffer the packet in an offline buffer (up to `max_buffer_mb` per source-destination pair). Deliver when Client B reconnects. Discard after `buffer_timeout_seconds`.
4. For BROADCAST packets (dst_node_id = all zeros): deliver to all connected clients except the sender.
5. For CONTROL packets destined for the server itself: process internally.

### 11.5 Rate Limiting

Each client has a token bucket rate limiter. On every incoming packet:
1. Check if client has consumed more than `rate_limit_packets_per_second` in the last second.
2. If over limit: drop packet (do not forward), log warning, increment client's rate_limit_violations counter.
3. After 10 consecutive violations: disconnect the client.

---

## 12. SERVER: session_manager.py

```python
# server/session_manager.py

import threading
from server.server_core import ClientSession


class SessionManager:
    """
    Thread-safe registry of all active client sessions.
    Provides lookup by node_id, list of all active sessions, etc.
    """

    def __init__(self):
        self._sessions: dict[str, ClientSession] = {}
        self._lock = threading.RLock()

    def add_session(self, session: ClientSession) -> None: ...
    def remove_session(self, node_id: str) -> None: ...
    def get_session(self, node_id: str) -> ClientSession | None: ...
    def get_all_sessions(self) -> list[ClientSession]: ...
    def get_session_count(self) -> int: ...
    def is_connected(self, node_id: str) -> bool: ...

    def broadcast(self, packet_bytes: bytes, exclude_node_id: str | None = None) -> int:
        """
        Enqueue packet_bytes into every connected client's send_queue (except excluded).
        Returns the number of clients the packet was queued to.
        """
        ...

    def multicast(self, packet_bytes: bytes, target_node_ids: list[str]) -> int:
        """
        Enqueue packet to a specific list of node IDs.
        Returns count of successfully queued deliveries.
        """
        ...
```

---

## 13. CLIENT: client_core.py

The client's networking module. Manages connection to server, handshake, and maintains the encrypted tunnel.

### 13.1 Connection Flow

```python
# client/client_core.py

class AegisCryptClient:
    """
    Manages the client's VPN tunnel to the AegisCrypt server.

    States: DISCONNECTED → CONNECTING → HANDSHAKING → CONNECTED → RECONNECTING → DISCONNECTED
    """

    def __init__(self, config):
        self.node_id: str = None          # Loaded from key_store or generated on first run
        self.public_key: bytes = None     # Loaded from key_store
        self.private_key: bytes = None    # Loaded from key_store (never transmitted)
        self.aes_key: bytes = None        # Set after handshake
        self.hmac_key: bytes = None       # Set after handshake
        self.server_node_id: str = None   # Learned during handshake
        self.session_sequence: int = 0    # Per-session packet counter
        self.replay_detector = ReplayDetector()
        self.blockchain = Blockchain(db_path, writable=False)
        self.file_transfer_manager: FileTransferManager = None
        self.network_monitor: NetworkMonitor = None
        self.state: ConnectionState = ConnectionState.DISCONNECTED
        # Callbacks for GUI
        self.on_state_change = None
        self.on_packet_received = None
        self.on_peer_list_updated = None
        self.on_blockchain_updated = None

    def connect(self, server_host: str, server_port: int) -> None:
        """Non-blocking. Starts connection in background thread."""
        ...

    def disconnect(self) -> None:
        """Gracefully close the tunnel."""
        ...

    def send_message(self, text: str, dst_node_id: str) -> None:
        """Send an encrypted MESSAGE packet to dst_node_id (or broadcast if dst_node_id is broadcast ID)."""
        ...

    def send_file(self, file_path: str, dst_node_ids: list[str]) -> list[str]:
        """Initiate file transfer. Returns list of transfer_ids."""
        ...

    def _run_handshake(self, sock) -> bool:
        """
        Execute the 5-step handshake described in Section 11.2.
        Returns True on success, False on failure.
        Updates self.aes_key, self.hmac_key, self.server_node_id.
        """
        ...

    def _reader_loop(self) -> None:
        """
        Blocking loop: reads packets from server socket.
        On each packet: decrypt → dispatch to appropriate handler.
        On error: trigger reconnection.
        """
        ...

    def _reconnect_loop(self) -> None:
        """
        Exponential backoff reconnection.
        Initial delay: config reconnect_initial_backoff_seconds (default 2s)
        Max delay: config reconnect_max_backoff_seconds (default 60s)
        Formula: delay = min(initial * 2^attempt, max)
        """
        ...
```

---

## 14. CLIENT: key_store.py

Handles private key persistence across sessions. The private key is the user's most sensitive data and must never be stored in plaintext.

```python
# client/key_store.py

import keyring
import base64
import uuid
import json
from pathlib import Path
from shared.ml_kem_engine import generate_keypair

KEYRING_SERVICE = "AegisCrypt"
KEYRING_USERNAME_PREFIX = "aegiscrypt_private_key_"


class KeyStore:
    """
    Manages the client's ML-KEM-768 key pair across sessions.

    Storage strategy (in priority order):
    1. OS keychain via `keyring` library (Windows DPAPI, macOS Keychain, Linux Secret Service)
    2. Fallback: AES-256-GCM encrypted local file with PBKDF2-derived key from user password

    The node_id (UUID4) is stored in a local JSON file (node_id.json) in the app data directory.
    The public key is derived from the blockchain on reconnection (server has it).
    The private key is the only sensitive item that must be persisted securely.
    """

    def __init__(self, app_data_dir: str):
        self._app_data_dir = Path(app_data_dir)
        self._app_data_dir.mkdir(parents=True, exist_ok=True)
        self._node_id_file = self._app_data_dir / "node_id.json"

    def get_or_create_identity(self) -> tuple[str, bytes, bytes]:
        """
        Load existing node_id and key pair, or generate a new one on first run.
        Returns: (node_id: str, public_key: bytes, private_key: bytes)
        The private key is loaded from keychain or encrypted file.
        """
        ...

    def save_private_key(self, node_id: str, private_key: bytes) -> None:
        """
        Save private key to OS keychain.
        Key is Base64-encoded before storage (keyring stores strings).
        Falls back to encrypted file if keychain unavailable.
        """
        ...

    def load_private_key(self, node_id: str) -> bytes | None:
        """
        Load private key from OS keychain.
        Returns None if not found.
        """
        ...

    def rotate_key(self) -> tuple[bytes, bytes]:
        """
        Generate a new key pair, save new private key, return (new_public_key, new_private_key).
        Caller is responsible for registering new public key with server.
        """
        ...
```

---

## 15. GUI SYSTEM: theme.py

Define the complete visual language here. Both server and client import this file.

```python
# shared (or both gui folders)/theme.py

# ── Color Palette ──────────────────────────────────────────────────────────
COLORS = {
    # Backgrounds
    "bg_primary":     "#0D1117",   # Main window background
    "bg_secondary":   "#161B22",   # Panel/sidebar background
    "bg_tertiary":    "#1C2128",   # Card/widget background
    "bg_hover":       "#21262D",   # Hover state background
    "bg_selected":    "#1F3A5F",   # Selected item background

    # Accent colors
    "accent_teal":    "#00D4AA",   # Primary accent — quantum teal
    "accent_blue":    "#2E86AB",   # Secondary accent
    "accent_purple":  "#7B2D8B",   # Tertiary (blockchain events)

    # Status colors
    "status_green":   "#3FB950",   # Connected / ACTIVE / Success
    "status_yellow":  "#D29922",   # Warning / Connecting
    "status_red":     "#F85149",   # Error / REVOKED / Disconnected
    "status_gray":    "#6E7681",   # Offline / Unknown

    # Text
    "text_primary":   "#E6EDF3",   # Main text
    "text_secondary": "#8B949E",   # Secondary/muted text
    "text_accent":    "#00D4AA",   # Accent text
    "text_code":      "#79C0FF",   # Monospace data (hashes, keys, IPs)

    # Graph colors
    "graph_upload":   "#00D4AA",   # Upload line color
    "graph_download": "#2E86AB",   # Download line color
    "graph_grid":     "#21262D",   # Grid lines

    # Borders
    "border":         "#30363D",   # Standard border
    "border_accent":  "#00D4AA",   # Highlighted border
}

# ── Typography ──────────────────────────────────────────────────────────────
FONTS = {
    "ui":       "Segoe UI" if sys.platform == "win32" else "SF Pro Display",
    "mono":     "JetBrains Mono",   # Fallback: Consolas (Win) / Menlo (Mac)
    "fallback": "Arial",
}
FONT_SIZES = {
    "xs":  10, "sm": 12, "md": 14, "lg": 16, "xl": 20, "xxl": 28, "hero": 40
}

# ── Master QSS Stylesheet ───────────────────────────────────────────────────
MASTER_QSS = """
QMainWindow, QDialog {
    background-color: #0D1117;
    color: #E6EDF3;
}
QWidget {
    background-color: transparent;
    color: #E6EDF3;
    font-family: 'Segoe UI', 'SF Pro Display', Arial;
    font-size: 13px;
}
QPushButton {
    background-color: #21262D;
    color: #E6EDF3;
    border: 1px solid #30363D;
    border-radius: 6px;
    padding: 8px 16px;
    font-weight: 500;
}
QPushButton:hover {
    background-color: #30363D;
    border-color: #00D4AA;
}
QPushButton:pressed {
    background-color: #1C2128;
}
QPushButton.primary {
    background-color: #00D4AA;
    color: #0D1117;
    border: none;
    font-weight: 600;
}
QPushButton.primary:hover {
    background-color: #00B894;
}
QPushButton.danger {
    background-color: transparent;
    color: #F85149;
    border: 1px solid #F85149;
}
QPushButton.danger:hover {
    background-color: #F85149;
    color: #0D1117;
}
QTableWidget {
    background-color: #161B22;
    border: 1px solid #30363D;
    border-radius: 8px;
    gridline-color: #21262D;
    selection-background-color: #1F3A5F;
}
QTableWidget::item {
    padding: 8px;
    border-bottom: 1px solid #21262D;
}
QHeaderView::section {
    background-color: #1C2128;
    color: #8B949E;
    font-weight: 600;
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    border: none;
    border-bottom: 2px solid #30363D;
    padding: 8px;
}
QScrollBar:vertical {
    background: #161B22;
    width: 8px;
    border-radius: 4px;
}
QScrollBar::handle:vertical {
    background: #30363D;
    border-radius: 4px;
    min-height: 20px;
}
QScrollBar::handle:vertical:hover {
    background: #6E7681;
}
QLineEdit, QTextEdit {
    background-color: #1C2128;
    color: #E6EDF3;
    border: 1px solid #30363D;
    border-radius: 6px;
    padding: 8px 12px;
}
QLineEdit:focus, QTextEdit:focus {
    border-color: #00D4AA;
}
QLabel {
    background-color: transparent;
}
QProgressBar {
    background-color: #21262D;
    border: none;
    border-radius: 3px;
    height: 6px;
    text-align: center;
}
QProgressBar::chunk {
    background-color: #00D4AA;
    border-radius: 3px;
}
QSplitter::handle {
    background-color: #30363D;
    width: 1px;
}
QToolTip {
    background-color: #21262D;
    color: #E6EDF3;
    border: 1px solid #00D4AA;
    border-radius: 4px;
    padding: 6px;
}
"""
```

---

## 16. GUI WIDGET: realtime_graph.py

This widget is used in both the server dashboard and client dashboard. It must be smooth, animated, and update at configurable Hz.

```python
# gui/widgets/realtime_graph.py

import pyqtgraph as pg
from PyQt6.QtWidgets import QWidget, QVBoxLayout
from PyQt6.QtCore import QTimer
from collections import deque
import time


class RealtimeGraph(QWidget):
    """
    A dual-line rolling-window bandwidth graph.
    Shows upload and download bandwidth over a configurable time window.

    Usage:
        graph = RealtimeGraph(history_seconds=60, update_hz=10)
        graph.push_sample(upload_bps=1_000_000, download_bps=2_000_000)
    """

    def __init__(
        self,
        history_seconds: int = 60,
        update_hz: int = 10,
        upload_color: str = "#00D4AA",
        download_color: str = "#2E86AB",
        parent=None
    ):
        super().__init__(parent)
        self._history_seconds = history_seconds
        self._max_points = history_seconds * update_hz
        self._upload_data   = deque(maxlen=self._max_points)
        self._download_data = deque(maxlen=self._max_points)
        self._timestamps    = deque(maxlen=self._max_points)
        self._setup_ui(upload_color, download_color)
        self._timer = QTimer()
        self._timer.timeout.connect(self._refresh)
        self._timer.start(int(1000 / update_hz))

    def _setup_ui(self, upload_color: str, download_color: str):
        """Configure pyqtgraph PlotWidget with dark theme, grid, legend."""
        pg.setConfigOptions(antialias=True)
        self._plot_widget = pg.PlotWidget()
        self._plot_widget.setBackground("#0D1117")
        self._plot_widget.showGrid(x=True, y=True, alpha=0.15)
        self._plot_widget.getAxis('left').setTextPen(pg.mkPen(color='#8B949E'))
        self._plot_widget.getAxis('bottom').setTextPen(pg.mkPen(color='#8B949E'))
        self._plot_widget.setLabel('left', 'Bandwidth', units='B/s', color='#8B949E')
        self._plot_widget.setLabel('bottom', 'Time', color='#8B949E')
        self._plot_widget.getPlotItem().getAxis('left').setStyle(tickFont=...) # small tick font
        # Upload line (teal)
        self._upload_curve = self._plot_widget.plot(
            pen=pg.mkPen(color=upload_color, width=2),
            name="Upload"
        )
        # Download line (blue)
        self._download_curve = self._plot_widget.plot(
            pen=pg.mkPen(color=download_color, width=2),
            name="Download"
        )
        # Fill under curves for area effect
        fill_upload   = pg.FillBetweenItem(self._upload_curve,   pg.PlotDataItem([0]*2), brush=pg.mkBrush(0, 212, 170, 30))
        fill_download = pg.FillBetweenItem(self._download_curve, pg.PlotDataItem([0]*2), brush=pg.mkBrush(46, 134, 171, 30))
        self._plot_widget.addItem(fill_upload)
        self._plot_widget.addItem(fill_download)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._plot_widget)

    def push_sample(self, upload_bps: float, download_bps: float):
        """Add a new data point. Thread-safe (call from any thread via signal or direct)."""
        now = time.time()
        self._timestamps.append(now)
        self._upload_data.append(upload_bps)
        self._download_data.append(download_bps)

    def _refresh(self):
        """Called by QTimer every (1000/hz)ms. Updates plot data."""
        if not self._timestamps:
            return
        now = time.time()
        times = [t - now for t in self._timestamps]  # relative seconds, negative = past
        self._upload_curve.setData(x=times, y=list(self._upload_data))
        self._download_curve.setData(x=times, y=list(self._download_data))
        # Auto-scale Y
        max_bw = max(max(self._upload_data, default=0), max(self._download_data, default=0))
        self._plot_widget.setYRange(0, max_bw * 1.2 if max_bw > 0 else 1_000_000)
        # Fix X range to history window
        self._plot_widget.setXRange(-self._history_seconds, 0)

    @staticmethod
    def format_bytes(bps: float) -> str:
        """Format bytes/sec as human-readable string: KB/s, MB/s, GB/s."""
        for unit, threshold in [("GB/s", 1e9), ("MB/s", 1e6), ("KB/s", 1e3)]:
            if bps >= threshold:
                return f"{bps/threshold:.1f} {unit}"
        return f"{bps:.0f} B/s"
```

---

## 17. SERVER GUI: main_window.py

```
The server main window has a fixed left sidebar (width: 240px) and a content area.

SIDEBAR:
  - AegisCrypt logo + "SERVER" label at top
  - Navigation items (with icons):
    · Overview
    · Connected Clients
    · File Transfers
    · Message Bus
    · Blockchain Explorer
    · Traffic History
    · Settings
  - Bottom: Server status indicator (IP:port, uptime, connection count)
  - Bottom: "Quantum-Safe" badge (green glowing pill shape when running)

CONTENT AREA:
  Renders the selected panel. Panel switches use a QStackedWidget with fade transition
  (achieved via QGraphicsOpacityEffect + QPropertyAnimation, duration=200ms).

Each sidebar nav item:
  - Normal state: dark background, secondary text color, icon
  - Hover: slightly lighter background
  - Active/Selected: left border accent line (3px teal), teal text, accent icon tint
```

### 17.1 Overview Panel Layout

```
┌─────────────────────────────────────────────────────────────────┐
│  STAT CARDS ROW (4 cards, equal width)                          │
│  [Connected Clients: 12] [↑ Upload: 45 MB/s] [↓ Down: 120 MB/s] [Blockchain: ✓ Valid]  │
├─────────────────────────────────────────────────────────────────┤
│  REALTIME BANDWIDTH GRAPH (full width, 300px height)            │
│  Rolling 60-second window. Upload (teal) + Download (blue)      │
│  Y-axis: auto-scaled. Legend top-right.                         │
├─────────────────────────────────────────────────────────────────┤
│  ACTIVE SESSIONS (scrollable list, compact rows)                │
│  Each row: [●Node ID][IP Address][↑ Upload][↓ Download][Duration][Actions: ✕ ↻] │
└─────────────────────────────────────────────────────────────────┘
```

### 17.2 Blockchain Explorer Panel Layout

```
┌─────────────────────────────────────────────────────────────────┐
│  TOOLBAR: [Chain Length: N blocks]  [Last Verified: 2min ago]   │
│           [Verify Chain ▶] [Export JSON ⬇]                      │
├─────────────────────────────────────────────────────────────────┤
│  BLOCK TABLE (headers: Index | Node ID | Type | Hash | Status | Timestamp) │
│  Color coded rows: REGISTRATION=normal, REVOCATION=red tint     │
│  Status badge: ACTIVE (green pill) / REVOKED (red pill)         │
│  Click row → expand detail panel below showing ALL block fields  │
├─────────────────────────────────────────────────────────────────┤
│  BLOCK DETAIL (collapsible, shown when row selected)            │
│  Shows: full block_hash, full prev_hash, full public_key_hash   │
│  Shows: raw key_version, ip_address, registration_timestamp     │
│  Shows: Hash Verification Status: ✓ VALID or ✗ MISMATCH        │
└─────────────────────────────────────────────────────────────────┘
```

---

## 18. CLIENT GUI: main_window.py

```
CLIENT SIDEBAR:
  - AegisCrypt logo + node_id (truncated to first 8 chars)
  - Navigation: Home | Peers | File Transfer | Messages | My Stats | Settings
  - Bottom: "QUANTUM-SAFE" animated shield — see Section 18.1

CONTENT AREA: QStackedWidget with fade transitions (200ms)
```

### 18.1 Quantum Shield Widget (quantum_shield.py)

This is the most visually distinctive element of the client UI.

```
The shield widget (200×200px, centered on the Home panel) shows:

CONNECTED state:
  - Dark teal shield shape (SVG or QPainter-drawn polygon)
  - Rotating glow ring animation (360° rotation, 3s duration, loop)
  - Pulsing inner fill (opacity oscillates 0.7–1.0, 2s period)
  - "QUANTUM-SAFE" text below shield in accent teal
  - "ML-KEM-768 | AES-256-GCM" small subtitle text
  - Lock icon in center of shield

CONNECTING state:
  - Yellow/amber shield
  - Spinning dashed border (not full glow)
  - "CONNECTING..." text

DISCONNECTED state:
  - Gray shield
  - No animation
  - "DISCONNECTED" text in red

Implementation:
  Use QPainter for the shield shape (drawPolygon with shield-shaped QPolygon).
  Use QPropertyAnimation on a custom "rotation" property for the glow ring.
  Use QTimer + sinusoidal opacity updates for the pulse effect.
```

### 18.2 Peers Panel

```
Grid layout (3 columns, responsive).
Each peer card (PeerCard widget, ~200px × 120px):
  - Node ID (first 8 chars + "..." truncation)
  - Status indicator: ● ONLINE (green) or ○ OFFLINE (gray)
  - IP address
  - Last seen (for offline peers)
  - Key version badge
  - Action buttons (appear on hover):
    [Send File ↑]  [Chat 💬]

Cards for ONLINE peers have a subtle glowing teal border.
Cards for OFFLINE peers are dimmed (0.5 opacity).
Cards animate in with a slide-up + fade-in when peer list updates.
```

### 18.3 File Transfer Panel

```
Two tabs: OUTGOING | INCOMING

OUTGOING TAB:
  Drop Zone (large, dashed border, centered):
    "Drop files here or click to browse"
    [Browse Files] button
  Destination selector: Checkbox list of online peers (multi-select allowed)
  [Send to Selected] button (primary style, disabled until file + destination selected)

  Active transfers list below:
  Each TransferCard widget:
    [Filename][Size] → [Destination Node ID]
    [██████████░░░░░░░] 68%  |  12.4 MB/s  |  ETA: 23s
    [Pause ⏸] [Cancel ✕]
    Shows: chunks_done / total_chunks

INCOMING TAB:
  Incoming transfer requests need UI accept/decline prompt.
  Then same progress card layout as outgoing.
  Completed transfers show: ✓ Verified | ✓ Saved to ~/Downloads/AegisCrypt/
```

### 18.4 Messages Panel

```
LEFT SIDEBAR (200px): Conversation list
  - "Group Chat" at top (all connected peers)
  - Individual peer conversations below
  - Unread badge (red circle with count)
  - Last message preview (truncated to 40 chars)
  - Click to open conversation

RIGHT PANEL: Chat view
  TOP: Peer name / "Group Chat" | Lock icon | "End-to-End Encrypted" label

  MESSAGE AREA (scrollable):
    Outgoing bubbles: right-aligned, teal background, dark text
    Incoming bubbles: left-aligned, #1C2128 background, light text
    Timestamp below each bubble (small, secondary color)
    Delivery status: ✓ (sent to server), ✓✓ (delivered to recipient)

  BOTTOM INPUT:
    [Text input field, expands up to 3 lines]  [Send ▶]
    "AES-256-GCM encrypted • Quantum-safe" label above input
```

---

## 19. ANIMATION AND TRANSITION GUIDELINES

All animations must be smooth (60fps target) and non-jarring.

| Transition | Duration | Easing | Implementation |
|---|---|---|---|
| Panel switch (sidebar nav) | 200ms | ease-in-out cubic | QPropertyAnimation on opacity |
| Peer card appear | 300ms | ease-out quad | Slide up 20px + fade in |
| Connection state change | 400ms | ease-in-out | Shield color + animation change |
| Transfer card appear/remove | 250ms | ease-out | Height expand/collapse |
| Stat card value update | 150ms | linear | Counter animation (count up/down) |
| Graph data | Continuous | N/A | pyqtgraph real-time update |
| Blockchain new block | 500ms | ease-out | Row slides in from top with teal highlight that fades |
| Status badge change | 200ms | ease | Background color crossfade |

Implement panel fade transitions like this:
```python
def switch_panel(self, new_panel_index: int):
    effect = QGraphicsOpacityEffect(self.stack)
    self.stack.setGraphicsEffect(effect)
    # Fade out
    anim_out = QPropertyAnimation(effect, b"opacity")
    anim_out.setDuration(200)
    anim_out.setStartValue(1.0)
    anim_out.setEndValue(0.0)
    # Switch panel on fade-out completion
    anim_out.finished.connect(lambda: self.stack.setCurrentIndex(new_panel_index))
    # Fade in
    anim_in = QPropertyAnimation(effect, b"opacity")
    anim_in.setDuration(200)
    anim_in.setStartValue(0.0)
    anim_in.setEndValue(1.0)
    # Chain: fade_out → switch → fade_in
    seq = QSequentialAnimationGroup()
    seq.addAnimation(anim_out)
    seq.addAnimation(anim_in)
    seq.start()
```

---

## 20. MESSAGING PROTOCOL

Messages are transmitted as encrypted MESSAGE packets. The payload JSON structure:

```json
{
    "message_id":    "UUID4",
    "conversation_id": "UUID4 — derived as SHA3-256(sorted([src_node_id, dst_node_id])[:16])",
    "sender_node_id": "UUID4",
    "recipient_node_id": "UUID4 or broadcast ID",
    "message_type":  "TEXT",
    "content":       "UTF-8 text content",
    "timestamp_ms":  1234567890123,
    "is_group":      false
}
```

Messages are persisted locally in a SQLite database (`messages.db`):
```sql
CREATE TABLE messages (
    message_id          TEXT PRIMARY KEY,
    conversation_id     TEXT NOT NULL,
    sender_node_id      TEXT NOT NULL,
    recipient_node_id   TEXT NOT NULL,
    content             TEXT NOT NULL,
    timestamp_ms        INTEGER NOT NULL,
    is_group            INTEGER NOT NULL DEFAULT 0,
    delivered           INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX idx_conversation ON messages(conversation_id, timestamp_ms);
```

The message database itself is encrypted at rest using SQLCipher or by encrypting each row's content with the HMAC key (use HMAC-SHA256 of the message_id as per-message encryption key).

---

## 21. CONTROL PACKET PAYLOADS

CONTROL packets are used for system-level signaling between server and clients.

```python
# Control message types
CTRL_DISCONNECT          = "DISCONNECT"          # Server → Client: you are being disconnected
CTRL_KEY_ROTATION_REQ    = "KEY_ROTATION_REQ"    # Server → Client: please rotate your key
CTRL_KEY_ROTATION_ACK    = "KEY_ROTATION_ACK"    # Client → Server: new public key after rotation
CTRL_PEER_CONNECTED      = "PEER_CONNECTED"      # Server → All: a new peer joined
CTRL_PEER_DISCONNECTED   = "PEER_DISCONNECTED"   # Server → All: a peer left
CTRL_BLOCKCHAIN_UPDATED  = "BLOCKCHAIN_UPDATED"  # Server → All: chain has new blocks (sync follows)
CTRL_PING                = "PING"                # Keep-alive
CTRL_PONG                = "PONG"                # Keep-alive response
CTRL_ERROR               = "ERROR"              # Error notification with code + message
CTRL_RATE_LIMIT_WARNING  = "RATE_LIMIT_WARNING" # Server → Client: slow down

# Control packet payload JSON:
{
    "type": "<one of the above>",
    "data": { ... }   # type-specific payload
}
```

---

## 22. ERROR CODES AND HANDLING

| Code | Name | Trigger | Handling |
|---|---|---|---|
| ERR-001 | BLOCKCHAIN_INTEGRITY_FAILURE | Chain verification fails | Server: halt all connections. Client: disconnect, alert user |
| ERR-002 | ML_KEM_HANDSHAKE_FAILURE | decapsulate produces wrong secret | Retry once; if fails, reject connection |
| ERR-003 | AES_GCM_AUTH_FAILURE | GCM tag verification fails | Drop packet; log; increment violation count |
| ERR-004 | REPLAY_ATTACK_DETECTED | Duplicate seq or bad timestamp | Drop packet; log; increment violation count |
| ERR-005 | NODE_NOT_IN_BLOCKCHAIN | Client not registered | In open mode: register. In closed mode: reject |
| ERR-006 | FILE_INTEGRITY_FAILURE | SHA3-256 mismatch on reassembled file | Request re-send of entire file |
| ERR-007 | PRIVATE_KEY_LOAD_FAILURE | Keychain access denied or missing | Prompt user for password / re-generate |
| ERR-008 | DISK_FULL | Write fails due to full disk | Alert user; pause transfers |
| ERR-009 | RATE_LIMIT_EXCEEDED | Packet rate > limit | Throttle; warn client |
| ERR-010 | PROTOCOL_VERSION_MISMATCH | Unknown version byte | Reject connection; tell user to update |

Never expose raw Python exception tracebacks in the GUI. Show user-friendly messages mapped from the error codes above.

---

## 23. LOGGING SYSTEM

Use Python's standard `logging` module throughout.

```python
# In every module, at the top:
import logging
logger = logging.getLogger(__name__)

# In main.py (server and client):
import logging
import logging.handlers

def setup_logging(log_file: str, level: str = "INFO"):
    log_level = getattr(logging, level.upper(), logging.INFO)
    formatter = logging.Formatter(
        fmt='%(asctime)s.%(msecs)03d [%(levelname)s] %(name)s: %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    # Console handler
    console = logging.StreamHandler()
    console.setFormatter(formatter)
    # Rotating file handler (10 MB per file, keep 5 backups)
    file_handler = logging.handlers.RotatingFileHandler(
        log_file, maxBytes=10*1024*1024, backupCount=5, encoding='utf-8'
    )
    file_handler.setFormatter(formatter)
    root = logging.getLogger()
    root.setLevel(log_level)
    root.addHandler(console)
    root.addHandler(file_handler)
```

Log these events at minimum:
- `INFO`: Connection established/lost, file transfer start/complete, key rotation, blockchain update
- `WARNING`: Rate limit violations, replay attempts, chain sync mismatch (not failure), slow client
- `ERROR`: Handshake failure, GCM auth failure, blockchain integrity failure, disk full
- `DEBUG`: Every packet received/sent (disabled in production)

---

## 24. STARTUP SEQUENCE

### Server Startup:
```
1. Load aegiscrypt.config.toml
2. Setup logging
3. Load or initialize blockchain (generate genesis block if first run)
4. Verify blockchain integrity — abort if COMPROMISED
5. Load server's own private key from OS keychain (or generate on first run)
6. Initialize NetworkMonitor, start sampling
7. Bind TCP socket to configured port
8. Start GUI (QApplication)
9. Start server accept loop in background thread
10. Display server dashboard with "LISTENING" status
```

### Client Startup:
```
1. Load aegiscrypt.config.toml
2. Setup logging
3. Load node identity and key pair from KeyStore (generate if first run)
4. Initialize local blockchain (empty until sync from server)
5. Initialize NetworkMonitor, FileTransferManager
6. Start GUI (QApplication)
7. If server address configured: auto-connect on startup
8. Display client dashboard with connection status
```

---

## 25. CROSS-PLATFORM PACKAGING

### requirements.txt
```
oqs-python>=0.10.0
cryptography>=41.0.0
PyQt6>=6.5.0
pyqtgraph>=0.13.3
keyring>=24.0.0
```

### Windows Packaging (PyInstaller):
```bash
pyinstaller --onefile --windowed \
  --name AegisCrypt-Server \
  --icon assets/shield_server.ico \
  --add-data "aegiscrypt.config.toml;." \
  --hidden-import oqs \
  --hidden-import PyQt6.sip \
  server/main.py

pyinstaller --onefile --windowed \
  --name AegisCrypt-Client \
  --icon assets/shield_client.ico \
  --add-data "aegiscrypt.config.toml;." \
  --hidden-import oqs \
  --hidden-import PyQt6.sip \
  client/main.py
```

### macOS Packaging (PyInstaller):
```bash
pyinstaller --onedir --windowed \
  --name AegisCrypt-Server \
  --icon assets/shield_server.icns \
  --add-data "aegiscrypt.config.toml:." \
  --osx-bundle-identifier com.aegiscrypt.server \
  server/main.py
# Then use create-dmg to create distributable DMG
```

### Cross-platform Path Handling:
All file paths must use `pathlib.Path` — never string concatenation with `/` or `\\`.
```python
from pathlib import Path
app_data = Path.home() / ".aegiscrypt"   # Works on Windows and macOS
```

On Windows: app data goes to `%APPDATA%\AegisCrypt\`
On macOS: app data goes to `~/Library/Application Support/AegisCrypt/`
Implement platform detection:
```python
import sys, os
def get_app_data_dir() -> Path:
    if sys.platform == "win32":
        return Path(os.environ.get("APPDATA", Path.home())) / "AegisCrypt"
    elif sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "AegisCrypt"
    else:
        return Path.home() / ".aegiscrypt"
```

---

## 26. TESTING REQUIREMENTS

Implement tests in `tests/` using Python's `unittest` module (no external test frameworks required).

### test_ml_kem_engine.py
- Test generate_keypair returns correct key sizes
- Test encapsulate + decapsulate produces identical shared secrets
- Test derive_session_keys produces 32-byte outputs, different for different node_id combos
- Test encapsulate with wrong public key length raises assertion

### test_blockchain.py
- Test genesis block creation and hash verification
- Test register_node appends correctly and updates head hash
- Test verify_chain returns True on untampered chain
- Test verify_chain returns (False, {first_compromised_index: 2}) when block 2 is tampered
- Test rotate_key creates REVOCATION + new REGISTRATION
- Test get_public_key returns None for revoked node
- Test serialize_chain + load_chain_from_json round-trip
- Test load_chain_from_json rejects tampered chain

### test_secure_channel.py
- Test encrypt_packet + decrypt_packet round-trip
- Test decrypt_packet raises SecurityError on bit flip in payload
- Test decrypt_packet raises SecurityError on bit flip in header (AAD tampered)
- Test ReplayDetector rejects duplicate sequence numbers
- Test ReplayDetector rejects timestamps outside ±30s window

### test_file_transfer.py
- Test compute_file_hash on known file matches expected SHA3-256
- Test count_chunks with various file sizes and chunk sizes
- Test chunk header serialization/deserialization round-trip

### test_packet_format.py
- Test build_header produces exactly 110 bytes
- Test parse_header correctly extracts all fields
- Test parse_header raises ValueError on wrong magic bytes
- Test parse_header raises ValueError on wrong version

---

## 27. PERFORMANCE GUIDELINES

### Never Load Files Entirely Into RAM:
```python
# CORRECT — streaming read:
def compute_file_hash(file_path):
    h = hashlib.sha3_256()
    with open(file_path, 'rb') as f:
        while chunk := f.read(1_048_576):
            h.update(chunk)
    return h.hexdigest()

# WRONG — never do this:
data = open(file_path, 'rb').read()  # Loads entire file into RAM
```

### Parallel Chunk Encryption:
```python
from concurrent.futures import ThreadPoolExecutor, as_completed

def encrypt_and_send_chunks(file_path, dst_node_ids, session):
    file_hash = compute_file_hash(file_path)
    file_size = os.path.getsize(file_path)
    total_chunks = count_chunks(file_size)
    transfer_id = str(uuid.uuid4())

    def process_chunk(chunk_index):
        with open(file_path, 'rb') as f:
            f.seek(chunk_index * CHUNK_SIZE)
            raw_chunk = f.read(CHUNK_SIZE)
        # Build chunk header, encrypt payload, send
        ...

    with ThreadPoolExecutor(max_workers=min(8, os.cpu_count())) as executor:
        futures = [executor.submit(process_chunk, i) for i in range(total_chunks)]
        for future in as_completed(futures):
            future.result()  # Raises exception if chunk failed
```

### Keep GUI Thread Free:
All operations that take more than 5ms must run in a QThread or Python thread.
Use Qt signals to send results back to the GUI thread.
```python
class WorkerThread(QThread):
    result_ready = pyqtSignal(object)
    error_occurred = pyqtSignal(str)

    def run(self):
        try:
            result = self.do_expensive_work()
            self.result_ready.emit(result)
        except Exception as e:
            self.error_occurred.emit(str(e))
```

---

## 28. SECURITY INVARIANTS — NEVER VIOLATE THESE

1. **Private keys never cross the network.** Under any circumstance. Not in logs, not in error messages.
2. **AES-256-GCM nonces are always random and never reused per session key.** Use `os.urandom(12)` every time.
3. **Blockchain blocks are never modified after creation.** Status changes = new blocks only.
4. **Chain integrity is verified on every server startup and on every client blockchain sync.** Not optional.
5. **If GCM tag verification fails, the packet is dropped and the connection is flagged.** Never process a packet with a failed authentication tag.
6. **Replay detection is always active.** The 30-second window and sequence number tracking cannot be disabled.
7. **The server cannot decrypt FILE_CHUNK or MESSAGE payloads.** It only forwards ciphertext. Do not add any server-side decryption for these types.
8. **The genesis block hash is the root of trust.** Never accept a blockchain that has a different genesis hash than the one received out-of-band on first connection.
9. **All file I/O is streaming.** No file is ever fully loaded into RAM during transfer.
10. **Sequence numbers are monotonically increasing per session.** They reset to 0 on new connection (new session key = new sequence space).

---

## 29. IMPLEMENTATION ORDER (RECOMMENDED)

Build and test in this order to catch integration issues early:

```
Phase 1 — Core Crypto (no networking, no GUI):
  1. shared/ml_kem_engine.py
  2. shared/packet_format.py
  3. shared/secure_channel.py
  4. shared/blockchain.py
  5. Run all unit tests → ALL MUST PASS before proceeding

Phase 2 — Networking (no GUI):
  6. shared/config.py
  7. shared/network_monitor.py
  8. shared/file_transfer.py
  9. server/session_manager.py
  10. server/relay_engine.py
  11. server/server_core.py (basic accept + handshake)
  12. client/key_store.py
  13. client/client_core.py (connect + handshake)
  14. Integration test: connect client to server, verify handshake, send test packet

Phase 3 — Complete Networking Features:
  15. File transfer: integrate file_transfer.py with server relay and client
  16. Messaging: implement message send/receive/persist
  17. Control packets: peer connect/disconnect notifications, key rotation
  18. Integration test: 3-client scenario, file transfer, messaging

Phase 4 — GUI:
  19. shared/theme.py
  20. Server GUI panels (start with overview, then others)
  21. Client GUI panels (start with home/status, then others)
  22. Wire GUI to networking via Qt signals
  23. Add animations and transitions

Phase 5 — Polish + Packaging:
  24. Error handling, user-friendly messages
  25. Settings panels (actually save/load config)
  26. System tray icon + notifications
  27. PyInstaller packaging for Windows and macOS
  28. End-to-end testing: two real machines or VMs
```

---

## 30. WHAT SUCCESS LOOKS LIKE

A correctly implemented AegisCrypt system will demonstrate all of the following:

- **Server starts**, generates genesis block, binds port, displays dashboard.
- **Multiple clients connect simultaneously**, each completes the 5-step ML-KEM handshake, derives unique session keys.
- **Peer discovery works**: each client sees all other connected clients via blockchain sync.
- **File transfer**: Client A sends a 10 GB file to Client B and Client C simultaneously. File chunking is visible in the dashboard. File is saved to Client B and C's download folder. SHA3-256 verification passes. Server never needed to decrypt the file.
- **Messaging**: Client A sends a group message, all connected clients receive it. Private messages work between any pair.
- **Blockchain explorer** shows all registered nodes with correct block hashes, timestamps, and status badges.
- **Bandwidth graphs** update smoothly in real-time on both server and client dashboards.
- **Key rotation**: Admin triggers rotation for a client node. Revocation block + new block appear in blockchain explorer. New session uses new keys.
- **Tamper test**: Manually corrupt one blockchain SQLite block. On next verify, system detects the exact block index that was tampered and reports it.
- **Large file test**: 50 GB file transfer maintains constant ~80 MB RAM usage (streaming, not loading into RAM).
- **Platform test**: Application runs natively on both Windows 11 and macOS 14 without modification.

---

*End of AegisCrypt Implementation Prompt — Version 1.0*
*This document is complete and self-contained. All specifications necessary to build the full system are contained herein.*
