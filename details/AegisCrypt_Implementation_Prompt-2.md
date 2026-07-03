# AegisCrypt — Complete Implementation Prompt

## HOW TO USE THIS PROMPT
This prompt is designed to be used alongside the AegisCrypt SRS+NFS document. Feed both documents together to your implementation AI. This prompt tells the AI **exactly how to build it** — the SRS tells it **what to build**. The implementation AI must read the SRS document first, then execute this prompt.

---

## CRITICAL INSTRUCTIONS — READ BEFORE WRITING ANY CODE

You are implementing **AegisCrypt**: a Quantum-Safe VPN with Blockchain-Based Key Management. The application name is **AegisCrypt**. Do not reference any AI tool, model, or assistant anywhere in comments, documentation, README, or UI text.

**Your absolute top priority is a working, error-free core system.** The GUI is secondary. A perfectly functional backend with a minimal GUI is far more valuable than a beautiful GUI with broken networking or cryptography. Follow this priority order strictly:

1. **CORE FIRST** — Cryptographic modules, blockchain ledger, network tunnel, file transfer engine
2. **INTEGRATION SECOND** — Server and client entry points that wire all modules together
3. **GUI LAST** — Streamlit dashboards that read from the working backend

Do not skip steps. Do not write GUI code before the backend is complete and logically verified.

---

## PHASE 1 — ENVIRONMENT AND DEPENDENCY SETUP

### 1.1 requirements.txt

Generate this file exactly:

```
oqs>=0.9.0
cryptography>=42.0.0
streamlit>=1.35.0
plotly>=5.20.0
pandas>=2.2.0
streamlit-autorefresh>=1.0.1
```

### 1.2 Dependency Verification

Before writing any other code, write a `verify_env.py` script that imports every dependency and prints a PASS/FAIL for each one. Include a check that specifically confirms `oqs.KeyEncapsulation('Kyber768')` can be instantiated. This script will be used to confirm the environment is ready before running the main application.

```python
# verify_env.py — run this first before anything else
import sys

checks = []

try:
    import oqs
    kem = oqs.KeyEncapsulation('Kyber768')
    checks.append(("oqs + Kyber768", True, f"version: {oqs.__version__ if hasattr(oqs, '__version__') else 'ok'}"))
except Exception as e:
    checks.append(("oqs + Kyber768", False, str(e)))

try:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives.kdf.hkdf import HKDF
    from cryptography.hazmat.primitives import hashes
    checks.append(("cryptography", True, "AESGCM + HKDF available"))
except Exception as e:
    checks.append(("cryptography", False, str(e)))

try:
    import streamlit
    checks.append(("streamlit", True, f"version: {streamlit.__version__}"))
except Exception as e:
    checks.append(("streamlit", False, str(e)))

try:
    import plotly
    checks.append(("plotly", True, f"version: {plotly.__version__}"))
except Exception as e:
    checks.append(("plotly", False, str(e)))

try:
    import pandas
    checks.append(("pandas", True, f"version: {pandas.__version__}"))
except Exception as e:
    checks.append(("pandas", False, str(e)))

print("\n=== AegisCrypt Environment Verification ===")
all_pass = True
for name, ok, detail in checks:
    status = "PASS" if ok else "FAIL"
    print(f"  [{status}] {name}: {detail}")
    if not ok:
        all_pass = False

print()
if all_pass:
    print("All checks passed. AegisCrypt is ready to run.")
else:
    print("One or more checks FAILED. Install missing dependencies before proceeding.")
    sys.exit(1)
```

### 1.3 oqs Installation Note

If `oqs` fails to install, the fallback is: `pip install open-quantum-safe`. The algorithm name to pass to `oqs.KeyEncapsulation()` may be either `'Kyber768'` or `'ML-KEM-768'` depending on the installed liboqs version. Write the `QuantumKeyExchange` class to try `'ML-KEM-768'` first, fall back to `'Kyber768'`, and raise a clear `RuntimeError` with installation instructions if neither works.

---

## PHASE 2 — PROJECT STRUCTURE

Create the following directory and file structure exactly. Create all `__init__.py` files as empty files. Create all directories before writing module code.

```
aegiscrypt/
├── verify_env.py
├── aegiscrypt_server.py
├── aegiscrypt_client.py
├── requirements.txt
├── start_server.sh
├── start_server.bat
├── start_client.sh
├── start_client.bat
├── config/
│   ├── server.json
│   └── client.json
├── crypto/
│   ├── __init__.py
│   ├── kem.py
│   └── symmetric.py
├── blockchain/
│   ├── __init__.py
│   ├── ledger.py
│   └── sync.py
├── network/
│   ├── __init__.py
│   ├── protocol.py
│   ├── tunnel.py
│   ├── file_transfer.py
│   └── messaging.py
├── monitor/
│   ├── __init__.py
│   └── stats.py
├── shared/
│   ├── __init__.py
│   └── state.py
├── gui/
│   ├── __init__.py
│   ├── server_dashboard.py
│   ├── client_dashboard.py
│   └── components.py
├── data/
│   └── .gitkeep
├── logs/
│   └── .gitkeep
└── downloads/
    └── .gitkeep
```

---

## PHASE 3 — CORE MODULE IMPLEMENTATION (DO THIS FIRST, IN ORDER)

Implement modules in this exact order. Do not proceed to the next module until the current one is complete and self-consistent.

### MODULE 3.1 — network/protocol.py

This module defines all constants. No external dependencies. Implement first.

```python
"""
AegisCrypt Protocol Constants
All packet types, error codes, and structural constants for the AegisCrypt protocol.
"""
import struct

# Packet type bytes (1-byte field in every packet)
class PacketType:
    HANDSHAKE_INIT     = 0x01  # Client sends public key to server
    HANDSHAKE_KEM      = 0x02  # Client sends ML-KEM ciphertext + HKDF salt
    HANDSHAKE_ACK      = 0x03  # Server sends its ciphertext back
    HANDSHAKE_COMPLETE = 0x04  # Bidirectional: tunnel is active
    MESSAGE            = 0x05  # Encrypted message payload
    FILE_HEADER        = 0x06  # File transfer announcement
    FILE_CHUNK         = 0x07  # One 1MB encrypted chunk
    FILE_ACK           = 0x08  # Transfer complete / integrity result
    BLOCKCHAIN_SYNC    = 0x09  # Ledger synchronization
    CONTROL            = 0x0A  # Control signals (kick, disconnect, etc.)
    PING               = 0x0B  # Heartbeat ping
    PONG               = 0x0C  # Heartbeat pong
    CLIENT_LIST        = 0x0D  # Server sends current peer list
    KEY_ROTATE         = 0x0E  # Trigger key rotation

# Control sub-types (carried in payload of CONTROL packets)
class ControlType:
    DISCONNECT            = 0x01
    KICK                  = 0x02
    DESTINATION_NOT_FOUND = 0x03
    MAX_CLIENTS           = 0x04
    DUPLICATE_NODE        = 0x05
    AUTH_FAILURE          = 0x06

# Error codes
class ErrorCode:
    SUCCESS                  = 0x00
    HANDSHAKE_FAILED         = 0x01
    CHAIN_INVALID            = 0x02
    AUTH_TAG_INVALID         = 0x03
    NODE_NOT_FOUND           = 0x04
    TRANSFER_INTEGRITY_FAIL  = 0x05
    MAX_CLIENTS_REACHED      = 0x06
    DUPLICATE_NODE           = 0x07
    SYNC_DIVERGE             = 0x08
    KEY_VERSION_MISMATCH     = 0x09
    PACKET_MALFORMED         = 0x0A
    TIMEOUT                  = 0x0B
    KICKED                   = 0x0C

# Packet structure constants
PACKET_HEADER_SIZE = 5          # 4 bytes length + 1 byte type
NONCE_SIZE         = 12         # AES-GCM nonce
TAG_SIZE           = 16         # AES-GCM auth tag
CHUNK_SIZE         = 1_048_576  # 1 MB per file chunk

# Special node IDs
BROADCAST_NODE_ID  = "BROADCAST" + "0" * 55   # 64-char broadcast address
GENESIS_PREV_HASH  = "0" * 64                  # Genesis block sentinel


def recv_exact(sock, n: int) -> bytes:
    """
    Read exactly n bytes from a socket. Blocks until all bytes received.
    Raises ConnectionError if socket closes before n bytes are received.
    """
    buf = bytearray()
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise ConnectionError(f"Socket closed after {len(buf)}/{n} bytes")
        buf.extend(chunk)
    return bytes(buf)


def recv_packet(sock) -> bytes:
    """
    Read one complete packet from the socket.
    Reads the 4-byte length header, then reads exactly that many body bytes.
    Returns the body (WITHOUT the 4-byte length header).
    Raises ConnectionError if socket closes mid-read.
    """
    header = recv_exact(sock, 4)
    body_len = struct.unpack('>I', header)[0]
    if body_len == 0:
        return b''
    if body_len > 500 * 1024 * 1024:
        raise ValueError(f"Packet length {body_len} exceeds 500MB safety limit")
    return recv_exact(sock, body_len)


def send_packet_raw(sock, data: bytes) -> None:
    """
    Send a fully formed packet (including 4-byte length header) over the socket.
    Caller must hold the per-connection send_lock before calling this.
    Uses sendall() — never send().
    """
    sock.sendall(data)
```

### MODULE 3.2 — crypto/kem.py

Implement the full `QuantumKeyExchange` class. This is the most critical module. Every method must be error-free.

**Critical implementation rules:**
- Try `'ML-KEM-768'` first, fall back to `'Kyber768'`. Store the working name at module level.
- `generate_keypair()` must create a **fresh** `oqs.KeyEncapsulation` instance every time. Do NOT reuse instances across calls.
- The `oqs.KeyEncapsulation` context must be kept alive during `decapsulate()` by passing `secret_key=private_key` to the constructor.
- `compute_node_id()` uses `hashlib.sha3_256`, NOT `sha256`.
- All methods must have complete docstrings with parameter types and return types.
- Wrap every oqs call in try/except and raise descriptive exceptions.

```python
"""
crypto/kem.py — ML-KEM-768 Post-Quantum Key Encapsulation
Implements key generation, encapsulation, and decapsulation using the
NIST-standardized ML-KEM-768 algorithm via the Open Quantum Safe library.
"""
import hashlib
import os
import logging

logger = logging.getLogger(__name__)

# Detect correct algorithm name at import time
_KEM_ALGO = None

def _get_kem_algo() -> str:
    global _KEM_ALGO
    if _KEM_ALGO is not None:
        return _KEM_ALGO
    try:
        import oqs
        for name in ['ML-KEM-768', 'Kyber768']:
            if name in oqs.get_enabled_kem_mechanisms():
                _KEM_ALGO = name
                logger.info(f"Using KEM algorithm: {name}")
                return name
        raise RuntimeError(
            f"Neither ML-KEM-768 nor Kyber768 found in enabled mechanisms. "
            f"Available: {oqs.get_enabled_kem_mechanisms()}"
        )
    except ImportError:
        raise RuntimeError(
            "The oqs package is not installed.\n"
            "Install with: pip install oqs\n"
            "If that fails: pip install open-quantum-safe"
        )


class QuantumKeyExchange:
    """
    Provides ML-KEM-768 key generation, encapsulation, and decapsulation.
    Eliminates all classical cryptographic dependencies for key exchange.

    Sizes:
        Public Key:   1184 bytes
        Private Key:  2400 bytes
        Ciphertext:   1088 bytes
        Shared Secret:  32 bytes
    """

    def __init__(self):
        self.algo = _get_kem_algo()

    def generate_keypair(self) -> tuple:
        """
        Generate a fresh ML-KEM-768 key pair.

        Returns:
            (public_key: bytes, private_key: bytes)
            public_key is 1184 bytes. private_key is 2400 bytes.

        Raises:
            RuntimeError: If key generation fails.
        """
        import oqs
        try:
            with oqs.KeyEncapsulation(self.algo) as kem:
                public_key = kem.generate_keypair()
                private_key = kem.export_secret_key()
            logger.debug(f"Generated ML-KEM keypair: pk={len(public_key)}b sk={len(private_key)}b")
            return public_key, private_key
        except Exception as e:
            raise RuntimeError(f"ML-KEM-768 key generation failed: {e}") from e

    def encapsulate(self, public_key: bytes) -> tuple:
        """
        Encapsulate a shared secret using the recipient's public key.

        Args:
            public_key: Recipient's 1184-byte ML-KEM-768 public key.

        Returns:
            (ciphertext: bytes, shared_secret: bytes)
            ciphertext is 1088 bytes. shared_secret is 32 bytes.

        Raises:
            ValueError: If public_key size is wrong.
            RuntimeError: If encapsulation fails.
        """
        import oqs
        if len(public_key) != 1184:
            raise ValueError(f"Expected 1184-byte public key, got {len(public_key)} bytes")
        try:
            with oqs.KeyEncapsulation(self.algo) as kem:
                ciphertext, shared_secret = kem.encap_secret(public_key)
            logger.debug(f"Encapsulated: ct={len(ciphertext)}b ss={len(shared_secret)}b")
            return ciphertext, shared_secret
        except Exception as e:
            raise RuntimeError(f"ML-KEM-768 encapsulation failed: {e}") from e

    def decapsulate(self, ciphertext: bytes, private_key: bytes) -> bytes:
        """
        Recover the shared secret using the private key and ciphertext.

        Args:
            ciphertext: 1088-byte ciphertext from encapsulate().
            private_key: 2400-byte private key from generate_keypair().

        Returns:
            shared_secret: 32 bytes. Identical to the encapsulator's shared_secret.

        Raises:
            ValueError: If sizes are wrong.
            RuntimeError: If decapsulation fails.
        """
        import oqs
        if len(ciphertext) != 1088:
            raise ValueError(f"Expected 1088-byte ciphertext, got {len(ciphertext)} bytes")
        try:
            with oqs.KeyEncapsulation(self.algo, secret_key=private_key) as kem:
                shared_secret = kem.decap_secret(ciphertext)
            logger.debug(f"Decapsulated: ss={len(shared_secret)}b")
            return shared_secret
        except Exception as e:
            raise RuntimeError(f"ML-KEM-768 decapsulation failed: {e}") from e

    @staticmethod
    def compute_node_id(public_key: bytes) -> str:
        """
        Compute the Node ID for a public key.
        Node ID = SHA3-256(public_key).hexdigest() — 64-char hex string.
        Deterministic: same public key always produces the same Node ID.

        Args:
            public_key: ML-KEM-768 public key bytes.

        Returns:
            64-character lowercase hex string.
        """
        return hashlib.sha3_256(public_key).hexdigest()
```

### MODULE 3.3 — crypto/symmetric.py

**Critical implementation rules:**
- Use `cryptography.hazmat.primitives.ciphers.aead.AESGCM`. Do NOT use PyCryptodome.
- Use `cryptography.hazmat.primitives.kdf.hkdf.HKDF` for key derivation.
- Generate nonces with `os.urandom(12)`. Never reuse a nonce.
- `build_packet()` produces: `[4-byte big-endian body_len][1-byte pkt_type][12-byte nonce][ciphertext+tag]`. The AESGCM class appends the 16-byte tag to ciphertext automatically — do NOT add it separately.
- `parse_packet()` must verify the GCM tag by calling AESGCM.decrypt(). If it raises `InvalidTag`, catch it and re-raise as `AuthenticationError`.
- `build_unencrypted_packet()` and `parse_unencrypted_packet()` are used ONLY during the pre-key-establishment handshake phase. After session keys exist, ALWAYS use the encrypted versions.

```python
"""
crypto/symmetric.py — AES-256-GCM Authenticated Encryption and HKDF Key Derivation
All symmetric cryptographic operations for AegisCrypt tunnel traffic.
"""
import os
import struct
import logging
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes
from cryptography.exceptions import InvalidTag

logger = logging.getLogger(__name__)


class AuthenticationError(Exception):
    """Raised when AES-GCM authentication tag verification fails."""
    pass


class AESCipher:
    """
    AES-256-GCM authenticated encryption with HKDF key derivation.
    All tunnel data is processed by this class. GCM auth tag guarantees
    both confidentiality and integrity on every packet.
    """

    AES_KEY_SIZE  = 32   # 256 bits
    HMAC_KEY_SIZE = 32   # 256 bits
    NONCE_SIZE    = 12   # 96 bits (GCM standard)
    TAG_SIZE      = 16   # 128 bits (appended by AESGCM automatically)

    @staticmethod
    def derive_keys(shared_secret: bytes, salt: bytes) -> tuple:
        """
        Derive AES-256 and HMAC keys from ML-KEM shared secret using HKDF-SHA256.

        Args:
            shared_secret: 32-byte ML-KEM shared secret.
            salt: 32-byte random salt exchanged during handshake.

        Returns:
            (aes_key: bytes, hmac_key: bytes) — each 32 bytes.
        """
        hkdf_aes = HKDF(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            info=b'aegiscrypt-aes-v1'
        )
        aes_key = hkdf_aes.derive(shared_secret)

        hkdf_hmac = HKDF(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            info=b'aegiscrypt-hmac-v1'
        )
        hmac_key = hkdf_hmac.derive(shared_secret)

        return aes_key, hmac_key

    @staticmethod
    def encrypt(plaintext: bytes, aes_key: bytes) -> tuple:
        """
        Encrypt plaintext with AES-256-GCM.

        Args:
            plaintext: Bytes to encrypt.
            aes_key: 32-byte AES key.

        Returns:
            (nonce: bytes, ciphertext_with_tag: bytes)
            nonce is 12 bytes. ciphertext_with_tag includes the 16-byte GCM tag.
        """
        nonce = os.urandom(AESCipher.NONCE_SIZE)
        aesgcm = AESGCM(aes_key)
        ciphertext_with_tag = aesgcm.encrypt(nonce, plaintext, None)
        return nonce, ciphertext_with_tag

    @staticmethod
    def decrypt(nonce: bytes, ciphertext_with_tag: bytes, aes_key: bytes) -> bytes:
        """
        Decrypt and verify AES-256-GCM ciphertext.

        Args:
            nonce: 12-byte nonce.
            ciphertext_with_tag: Ciphertext with appended 16-byte GCM tag.
            aes_key: 32-byte AES key.

        Returns:
            Decrypted plaintext bytes.

        Raises:
            AuthenticationError: If the GCM auth tag is invalid.
        """
        aesgcm = AESGCM(aes_key)
        try:
            return aesgcm.decrypt(nonce, ciphertext_with_tag, None)
        except InvalidTag:
            logger.warning("AES-GCM authentication tag FAILED — packet rejected")
            raise AuthenticationError("GCM authentication tag invalid. Packet may be tampered.")

    @staticmethod
    def build_packet(pkt_type: int, payload: bytes, aes_key: bytes) -> bytes:
        """
        Build a complete encrypted AegisCrypt wire packet.

        Wire format:
            [4 bytes: big-endian body length]
            [1 byte:  packet type]
            [12 bytes: nonce]
            [N bytes: ciphertext+tag]

        body_len = 1 + 12 + len(ciphertext+tag)

        Args:
            pkt_type: PacketType constant.
            payload: Plaintext bytes to encrypt.
            aes_key: 32-byte session AES key.

        Returns:
            Complete binary packet for socket.sendall().
        """
        nonce, ciphertext_with_tag = AESCipher.encrypt(payload, aes_key)
        body = bytes([pkt_type]) + nonce + ciphertext_with_tag
        header = struct.pack('>I', len(body))
        return header + body

    @staticmethod
    def parse_packet(body: bytes, aes_key: bytes) -> tuple:
        """
        Parse and decrypt a complete wire packet body (header already stripped by recv_packet).

        Args:
            body: Packet body = [1-byte type][12-byte nonce][ciphertext+tag]. No length header.
            aes_key: 32-byte session AES key.

        Returns:
            (pkt_type: int, plaintext_payload: bytes)

        Raises:
            AuthenticationError: If GCM tag invalid.
            ValueError: If packet is malformed (too short).
        """
        min_size = 1 + AESCipher.NONCE_SIZE + AESCipher.TAG_SIZE
        if len(body) < min_size:
            raise ValueError(f"Packet body too short: {len(body)} bytes (minimum {min_size})")
        pkt_type = body[0]
        nonce = body[1:1 + AESCipher.NONCE_SIZE]
        ciphertext_with_tag = body[1 + AESCipher.NONCE_SIZE:]
        plaintext = AESCipher.decrypt(nonce, ciphertext_with_tag, aes_key)
        return pkt_type, plaintext

    @staticmethod
    def build_unencrypted_packet(pkt_type: int, payload: bytes) -> bytes:
        """
        Build an unencrypted packet for use ONLY during the initial handshake phase
        (before session keys are established).
        Wire format: [4-byte body_len][1-byte type][payload]
        After handshake is complete, use build_packet() exclusively.
        """
        body = bytes([pkt_type]) + payload
        return struct.pack('>I', len(body)) + body

    @staticmethod
    def parse_unencrypted_packet(body: bytes) -> tuple:
        """
        Parse an unencrypted packet body. For handshake phase only.
        Returns (pkt_type: int, payload: bytes).
        """
        if len(body) < 1:
            raise ValueError("Empty packet body")
        return body[0], body[1:]
```

### MODULE 3.4 — blockchain/ledger.py

This is the second most critical module after the cryptography.

**Critical implementation rules:**
- ALL state-modifying operations acquire `self._lock`.
- `_compute_hash()` is a pure module-level function (not a method) — this makes it testable in isolation.
- The hash computation concatenates exactly these fields as strings, in this exact order, with no delimiter: `str(block_index) + str(timestamp) + node_id + public_key_b64 + previous_hash + str(key_version) + node_type`. Hash the UTF-8 encoding of this string.
- `_persist_block()` writes SQLite first, then JSON atomically (write to `.tmp` file then `os.replace()`).
- `verify_chain()` re-derives EVERY block_hash from its stored fields and compares. Never trust stored hashes.
- `get_public_key()` iterates the chain in REVERSE to find the most recent block for a node_id.
- `merge_from_sync()` validates EVERY incoming block before appending — not just checking the last one.
- Use `base64.b64encode(public_key).decode('utf-8')` for storage. Decode with `base64.b64decode()` when reading back.

```python
"""
blockchain/ledger.py — Append-Only Blockchain Key Directory
Replaces Certificate Authorities with a tamper-evident, locally replicated,
SHA3-256 hash-chained ledger of ML-KEM-768 public keys.
"""
import hashlib
import json
import sqlite3
import base64
import time
import os
import threading
import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


class Block:
    """Represents one block in the AegisCrypt blockchain."""

    __slots__ = ('block_index', 'timestamp', 'node_id', 'public_key_b64',
                 'previous_hash', 'block_hash', 'key_version', 'node_type')

    def __init__(self, block_index: int, timestamp: float, node_id: str,
                 public_key_b64: str, previous_hash: str, block_hash: str,
                 key_version: int, node_type: str):
        self.block_index    = block_index
        self.timestamp      = timestamp
        self.node_id        = node_id
        self.public_key_b64 = public_key_b64
        self.previous_hash  = previous_hash
        self.block_hash     = block_hash
        self.key_version    = key_version
        self.node_type      = node_type

    def to_dict(self) -> dict:
        return {
            'block_index':    self.block_index,
            'timestamp':      self.timestamp,
            'node_id':        self.node_id,
            'public_key_b64': self.public_key_b64,
            'previous_hash':  self.previous_hash,
            'block_hash':     self.block_hash,
            'key_version':    self.key_version,
            'node_type':      self.node_type,
        }

    @staticmethod
    def from_dict(d: dict) -> 'Block':
        return Block(
            block_index    = d['block_index'],
            timestamp      = d['timestamp'],
            node_id        = d['node_id'],
            public_key_b64 = d['public_key_b64'],
            previous_hash  = d['previous_hash'],
            block_hash     = d['block_hash'],
            key_version    = d['key_version'],
            node_type      = d['node_type'],
        )

    def public_key_bytes(self) -> bytes:
        return base64.b64decode(self.public_key_b64)


def _compute_hash(block_index: int, timestamp: float, node_id: str,
                  public_key_b64: str, previous_hash: str,
                  key_version: int, node_type: str) -> str:
    """
    Compute SHA3-256 hash of all block fields.
    Pure function — no side effects. Used both for creation and verification.
    Field order is fixed and must never change.
    """
    raw = (str(block_index) + str(timestamp) + node_id +
           public_key_b64 + previous_hash + str(key_version) + node_type)
    return hashlib.sha3_256(raw.encode('utf-8')).hexdigest()


GENESIS_PREVIOUS_HASH = '0' * 64


class BlockchainLedger:
    """
    Append-only, SHA3-256 hash-chained blockchain for ML-KEM public key registration.
    Replaces Certificate Authorities. Any modification to a past block is immediately
    detectable because it breaks all subsequent hash links.
    """

    def __init__(self, json_path: str, db_path: str):
        self._json_path = Path(json_path)
        self._db_path   = Path(db_path)
        self._chain: list = []  # list of Block
        self._lock = threading.Lock()

        self._json_path.parent.mkdir(parents=True, exist_ok=True)
        self._db_path.parent.mkdir(parents=True, exist_ok=True)

        self._init_db()
        self._load_from_db()

    def _init_db(self):
        conn = sqlite3.connect(str(self._db_path))
        try:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS blocks (
                    block_index    INTEGER PRIMARY KEY,
                    timestamp      REAL    NOT NULL,
                    node_id        TEXT    NOT NULL,
                    public_key_b64 TEXT    NOT NULL,
                    previous_hash  TEXT    NOT NULL,
                    block_hash     TEXT    NOT NULL,
                    key_version    INTEGER NOT NULL DEFAULT 0,
                    node_type      TEXT    NOT NULL DEFAULT 'CLIENT'
                )
            ''')
            conn.execute('CREATE INDEX IF NOT EXISTS idx_node_id    ON blocks(node_id)')
            conn.execute('CREATE INDEX IF NOT EXISTS idx_block_index ON blocks(block_index)')
            conn.commit()
        finally:
            conn.close()

    def _load_from_db(self):
        conn = sqlite3.connect(str(self._db_path))
        try:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                'SELECT * FROM blocks ORDER BY block_index ASC'
            ).fetchall()
            self._chain = [Block.from_dict(dict(row)) for row in rows]
        finally:
            conn.close()
        if self._chain:
            logger.info(f"Loaded {len(self._chain)} blocks from {self._db_path}")

    def _persist_block(self, block: Block):
        """Persist a new block to SQLite and JSON atomically. Call while holding self._lock."""
        # 1. SQLite (fast, transactional)
        conn = sqlite3.connect(str(self._db_path))
        try:
            conn.execute('''
                INSERT INTO blocks
                    (block_index, timestamp, node_id, public_key_b64,
                     previous_hash, block_hash, key_version, node_type)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (block.block_index, block.timestamp, block.node_id,
                  block.public_key_b64, block.previous_hash, block.block_hash,
                  block.key_version, block.node_type))
            conn.commit()
        finally:
            conn.close()

        # 2. JSON (atomic via temp file + rename)
        tmp = self._json_path.with_suffix('.tmp')
        try:
            with open(tmp, 'w', encoding='utf-8') as f:
                json.dump([b.to_dict() for b in self._chain], f, indent=2)
            os.replace(str(tmp), str(self._json_path))
        except Exception as e:
            logger.error(f"JSON ledger write failed: {e}")
            if tmp.exists():
                tmp.unlink(missing_ok=True)

    def create_genesis_block(self, server_node_id: str, server_public_key: bytes) -> Block:
        """
        Create and persist the Genesis Block (block_index = 0).
        Must be called exactly once, when the server starts fresh.

        Raises:
            RuntimeError: If blockchain already has blocks.
        """
        with self._lock:
            if self._chain:
                raise RuntimeError("Cannot create genesis block: blockchain already has blocks")
            pk_b64 = base64.b64encode(server_public_key).decode('utf-8')
            ts = time.time()
            bh = _compute_hash(0, ts, server_node_id, pk_b64,
                               GENESIS_PREVIOUS_HASH, 0, 'SERVER')
            genesis = Block(
                block_index    = 0,
                timestamp      = ts,
                node_id        = server_node_id,
                public_key_b64 = pk_b64,
                previous_hash  = GENESIS_PREVIOUS_HASH,
                block_hash     = bh,
                key_version    = 0,
                node_type      = 'SERVER'
            )
            self._chain.append(genesis)
            self._persist_block(genesis)
            logger.info(f"Genesis block created. Server node: {server_node_id[:16]}...")
            return genesis

    def add_block(self, node_id: str, public_key: bytes,
                  node_type: str = 'CLIENT', key_version: int = 0) -> Block:
        """
        Append a new block. Thread-safe.

        Args:
            node_id: SHA3-256(public_key) hex string.
            public_key: Raw ML-KEM public key bytes.
            node_type: 'SERVER' or 'CLIENT'.
            key_version: 0 for new registration, incremented for key rotation.

        Returns:
            The newly created Block.
        """
        with self._lock:
            if not self._chain:
                raise RuntimeError("Cannot add block: no genesis block exists")
            prev   = self._chain[-1]
            pk_b64 = base64.b64encode(public_key).decode('utf-8')
            ts     = time.time()
            idx    = prev.block_index + 1
            bh     = _compute_hash(idx, ts, node_id, pk_b64,
                                   prev.block_hash, key_version, node_type)
            block = Block(
                block_index    = idx,
                timestamp      = ts,
                node_id        = node_id,
                public_key_b64 = pk_b64,
                previous_hash  = prev.block_hash,
                block_hash     = bh,
                key_version    = key_version,
                node_type      = node_type
            )
            self._chain.append(block)
            self._persist_block(block)
            logger.info(f"Block {idx} added: {node_id[:16]}... type={node_type} v={key_version}")
            return block

    def verify_chain(self) -> tuple:
        """
        Verify complete blockchain integrity. Re-derives every block hash from scratch.

        Returns:
            (is_valid: bool, message: str)
        """
        with self._lock:
            chain = list(self._chain)

        if not chain:
            return True, "Chain is empty (valid)"

        # Verify genesis previous_hash sentinel
        if chain[0].previous_hash != GENESIS_PREVIOUS_HASH:
            return False, f"Genesis block has invalid previous_hash"

        for i, block in enumerate(chain):
            # Re-derive hash from stored field values
            expected = _compute_hash(
                block.block_index, block.timestamp, block.node_id,
                block.public_key_b64, block.previous_hash,
                block.key_version, block.node_type
            )
            if block.block_hash != expected:
                return False, f"Block {i} hash mismatch — chain is TAMPERED"

            # Verify chain link
            if i > 0:
                if block.previous_hash != chain[i - 1].block_hash:
                    return False, f"Block {i} broken chain link"

            # Verify sequential index
            if block.block_index != i:
                return False, f"Block at position {i} has index {block.block_index}"

        return True, f"Chain valid. {len(chain)} blocks verified."

    def get_public_key(self, node_id: str) -> Optional[bytes]:
        """
        Get the most recent public key for a node (highest block_index).
        Returns None if node not found.
        """
        with self._lock:
            for block in reversed(self._chain):
                if block.node_id == node_id:
                    return block.public_key_bytes()
        return None

    def get_key_version(self, node_id: str) -> int:
        """Return the current key version for a node, or -1 if not found."""
        with self._lock:
            for block in reversed(self._chain):
                if block.node_id == node_id:
                    return block.key_version
        return -1

    def get_all_blocks(self) -> list:
        """Return a snapshot copy of all blocks."""
        with self._lock:
            return list(self._chain)

    def get_length(self) -> int:
        with self._lock:
            return len(self._chain)

    def serialize_for_sync(self) -> str:
        """Serialize full blockchain to JSON string for network sync."""
        with self._lock:
            return json.dumps([b.to_dict() for b in self._chain])

    def merge_from_sync(self, json_str: str) -> tuple:
        """
        Merge blocks received from a peer. Only appends new, valid blocks.

        Args:
            json_str: JSON string of block list from peer.

        Returns:
            (success: bool, message: str)
        """
        try:
            incoming = [Block.from_dict(d) for d in json.loads(json_str)]
        except Exception as e:
            return False, f"Failed to parse sync data: {e}"

        added = 0
        with self._lock:
            local_len = len(self._chain)
            for block in incoming:
                if block.block_index < local_len:
                    continue  # Already have this block
                if block.block_index != local_len:
                    return False, f"Sync gap: expected {local_len}, got {block.block_index}"
                # Verify incoming block
                expected = _compute_hash(
                    block.block_index, block.timestamp, block.node_id,
                    block.public_key_b64, block.previous_hash,
                    block.key_version, block.node_type
                )
                if block.block_hash != expected:
                    return False, f"Incoming block {block.block_index} has invalid hash"
                if self._chain:
                    if block.previous_hash != self._chain[-1].block_hash:
                        return False, f"Incoming block {block.block_index} broken chain link"
                self._chain.append(block)
                self._persist_block(block)
                local_len += 1
                added += 1

        return True, f"Sync complete. Added {added} new blocks."
```

### MODULE 3.5 — network/tunnel.py

Implement `TunnelManager` for server and client modes.

**Critical threading rules:**
- One daemon thread per client connection for receiving.
- One `threading.Lock` per client connection for sending (prevents concurrent send corruption).
- `self._clients_lock` protects the entire `self._clients` dict.
- All receive loops: catch `ConnectionError`, `OSError`, `EOFError` → log disconnect → call `_handle_disconnect()`.

**Client registry per entry:**
```python
{
    'node_id':          str,
    'socket':           socket.socket,
    'aes_key':          bytes,
    'hmac_key':         bytes,
    'username':         str,
    'ip_address':       str,
    'connection_time':  float,
    'bytes_sent':       int,
    'bytes_received':   int,
    'last_seen':        float,
    'send_lock':        threading.Lock(),
}
```

**Handshake — Server side (implement EXACTLY in this order):**
1. Send: `build_unencrypted_packet(HANDSHAKE_INIT, server_public_key + server_node_id.encode())`
2. Receive: client's HANDSHAKE_INIT → parse `client_public_key` (first 1184 bytes) + `client_node_id` (remaining 64 bytes)
3. Validate: `assert sha3_256(client_public_key).hexdigest() == client_node_id` — drop connection if fail
4. Server encapsulates: `server_ct, server_ss = kem.encapsulate(client_public_key)`
5. Generate `hkdf_salt = os.urandom(32)`
6. Send: `build_unencrypted_packet(HANDSHAKE_ACK, server_node_id.encode() + server_ct + hkdf_salt)`
7. Receive: client's HANDSHAKE_KEM → parse `client_ct` (1088 bytes)
8. Server decapsulates: `client_ss = kem.decapsulate(client_ct, server_private_key)`
9. Compute: `session_secret = bytes(a^b for a,b in zip(server_ss, client_ss))`
10. Derive: `aes_key, hmac_key = AESCipher.derive_keys(session_secret, hkdf_salt)`
11. Send: `build_packet(HANDSHAKE_COMPLETE, b'OK', aes_key)` (first encrypted packet)
12. Receive: client HANDSHAKE_COMPLETE (decrypt with aes_key to verify) — if this decrypts correctly, both sides have the same session key.

**Handshake — Client side (implement EXACTLY in this order):**
1. Generate client keypair: `pub, priv = kem.generate_keypair()`
2. Compute: `client_node_id = kem.compute_node_id(pub)`
3. Receive: server's HANDSHAKE_INIT → parse `server_public_key` (1184 bytes) + `server_node_id` (64 bytes)
4. Optionally validate server_public_key against blockchain ledger
5. Client encapsulates: `client_ct, client_ss = kem.encapsulate(server_public_key)`
6. Send: `build_unencrypted_packet(HANDSHAKE_INIT, pub + client_node_id.encode())`
7. Receive: server's HANDSHAKE_ACK → parse `server_node_id` (64 bytes) + `server_ct` (1088 bytes) + `hkdf_salt` (32 bytes)
8. Client decapsulates: `server_ss = kem.decapsulate(server_ct, priv)`
9. Compute: `session_secret = bytes(a^b for a,b in zip(server_ss, client_ss))`
10. Derive: `aes_key, hmac_key = AESCipher.derive_keys(session_secret, hkdf_salt)`
11. Send: `build_packet(HANDSHAKE_KEM, client_ct, aes_key)` — NOTE: this IS encrypted now
12. Receive: server's HANDSHAKE_COMPLETE (decrypt with aes_key) — success if no exception

**IMPORTANT NOTE ON STEP 11 (client):**
The sequence has the client sending HANDSHAKE_KEM after deriving the session key. However at step 6, the client_ct needs to be sent BEFORE the server can decapsulate and derive the key. The implementation must keep client_ct in memory and send it at step 11 encrypted with the session key. If encrypted HANDSHAKE_KEM causes bootstrap issues, send client_ct unencrypted in step 6 along with HANDSHAKE_INIT, then skip the encrypted HANDSHAKE_KEM step. Implement whichever is simpler and consistent between both sides.

**Simplified alternative handshake (use this if the above causes confusion):**
1. Client sends: `[1184-byte pub_key][64-byte node_id]` unencrypted
2. Server sends: `[1184-byte server_pub_key][64-byte server_node_id][1088-byte server_ct][32-byte salt]` unencrypted
3. Client encapsulates server_pub_key → `(client_ct, client_ss)`; decapsulates server_ct → `server_ss`; computes `session_secret = XOR(client_ss, server_ss)`; derives keys
4. Client sends: `[1088-byte client_ct]` unencrypted
5. Server decapsulates client_ct → `client_ss`; computes `session_secret = XOR(server_ss, client_ss)`; derives keys
6. Both sides are now synchronized. Exchange encrypted PING/PONG to verify.

**Use whichever handshake approach produces working code.** The key requirement is that both sides end up with the same `aes_key` derived from the same `session_secret` and `hkdf_salt`.

**send() method (must be exactly this):**
```python
def send(self, destination_node_id: str, pkt_type: int, payload: bytes) -> bool:
    with self._clients_lock:
        client = self._clients.get(destination_node_id)
    if not client:
        return False
    packet = AESCipher.build_packet(pkt_type, payload, client['aes_key'])
    with client['send_lock']:
        try:
            send_packet_raw(client['socket'], packet)
            client['bytes_sent'] += len(packet)
            return True
        except OSError as e:
            logger.error(f"Send to {destination_node_id[:8]} failed: {e}")
            return False
```

**broadcast() method:**
```python
def broadcast(self, pkt_type: int, payload: bytes, exclude_node_id: str = None) -> int:
    with self._clients_lock:
        targets = list(self._clients.keys())
    sent = 0
    for nid in targets:
        if nid == exclude_node_id:
            continue
        if self.send(nid, pkt_type, payload):
            sent += 1
    return sent
```

**Heartbeat (server-side):**
Run a daemon thread that every `heartbeat_interval` seconds sends PING to all clients. Track `last_seen` per client. If `now - client['last_seen'] > heartbeat_timeout`, call `_handle_disconnect(node_id)` and close the socket.

### MODULE 3.6 — network/file_transfer.py

**Architecture:**
- `FileTransferEngine` owns a `ThreadPoolExecutor(max_workers=config['file_transfer_workers'])`.
- `send_file(filepath, destination_node_ids, tunnel_manager, progress_callback)` submits one `_send_task` per destination.
- `_send_task` is the complete file sending pipeline for one (file, destination) pair.
- Incoming file handling via `handle_file_header()` and `handle_file_chunk()` — called by the tunnel receive loop.

**FILE_HEADER payload (JSON):**
```json
{
    "transfer_id": "uuid4-string",
    "filename": "example.zip",
    "total_size": 1073741824,
    "total_chunks": 1024,
    "sha3_hash": "64-char hex",
    "sender_node_id": "64-char hex",
    "destination_node_id": "64-char hex"
}
```

**FILE_CHUNK payload (binary — NOT JSON for performance):**
```
[36 bytes: transfer_id as UTF-8]
[8 bytes: chunk_index as big-endian uint64]
[12 bytes: nonce]
[N bytes: encrypted chunk data (AES-256-GCM, tag appended)]
```

The chunk data is encrypted with `AESCipher.encrypt(chunk_bytes, aes_key)` where `aes_key` is the session key. The nonce is stored in the packet so the receiver can decrypt.

**FILE_ACK payload (JSON):**
```json
{
    "transfer_id": "uuid4-string",
    "success": true,
    "error": null,
    "sender_node_id": "64-char hex"
}
```

**_send_task implementation:**
```python
def _send_task(filepath, destination_node_id, transfer_id, tunnel_manager, progress_cb):
    path = Path(filepath)
    total_size = path.stat().st_size
    total_chunks = (total_size + CHUNK_SIZE - 1) // CHUNK_SIZE
    
    # Compute SHA3-256 of entire file (read once before sending)
    sha3 = hashlib.sha3_256()
    with open(path, 'rb') as f:
        while chunk := f.read(CHUNK_SIZE):
            sha3.update(chunk)
    file_hash = sha3.hexdigest()
    
    # Get session AES key for destination
    aes_key = tunnel_manager.get_session_key(destination_node_id)
    
    # Send FILE_HEADER
    header = json.dumps({...}).encode()
    tunnel_manager.send(destination_node_id, PacketType.FILE_HEADER, header)
    
    # Send chunks
    bytes_sent = 0
    start_time = time.time()
    with open(path, 'rb') as f:
        for chunk_idx in range(total_chunks):
            chunk_data = f.read(CHUNK_SIZE)
            nonce, ct = AESCipher.encrypt(chunk_data, aes_key)
            chunk_payload = (
                transfer_id.encode('utf-8')[:36] +
                struct.pack('>Q', chunk_idx) +
                nonce + ct
            )
            tunnel_manager.send(destination_node_id, PacketType.FILE_CHUNK, chunk_payload)
            bytes_sent += len(chunk_data)
            elapsed = time.time() - start_time
            speed = bytes_sent / elapsed if elapsed > 0 else 0
            if progress_cb:
                progress_cb(transfer_id, chunk_idx + 1, total_chunks, bytes_sent, total_size, speed)
```

**Receiver reassembly:**
- `handle_file_header()` creates a `ChunkBuffer(transfer_id, total_chunks, total_size, sha3_hash, save_path)`.
- `handle_file_chunk()` parses the binary format, decrypts the chunk with the sender's session AES key, stores in a `dict[chunk_index] = plaintext_chunk`.
- When `len(received) == total_chunks`: write chunks in order to disk, compute SHA3-256, compare with header hash, send FILE_ACK.

### MODULE 3.7 — network/messaging.py

**Message payload (JSON):**
```json
{
    "message_id": "uuid4",
    "sender_node_id": "64-char hex",
    "sender_username": "display name",
    "destination_node_id": "64-char hex or BROADCAST...",
    "content": "plaintext message",
    "timestamp": 1234567890.123
}
```

**SQLite schema for messages.db:**
```sql
CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    message_id TEXT UNIQUE NOT NULL,
    sender_node_id TEXT NOT NULL,
    sender_username TEXT NOT NULL,
    direction TEXT NOT NULL,
    content TEXT NOT NULL,
    destination_node_id TEXT NOT NULL,
    timestamp REAL NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
)
```

`send_message(content, destination_node_id, tunnel_manager)` must:
1. Build the message dict with a new uuid4 message_id and current timestamp.
2. Encrypt as a MESSAGE packet and call `tunnel_manager.send()`.
3. Persist to SQLite with direction='SENT'.
4. Add to `shared_state.messages`.

`handle_received_message(payload, sender_aes_key)` must:
1. Decrypt the payload to get the JSON.
2. Parse the JSON dict.
3. Persist to SQLite with direction='RECEIVED'.
4. Add to `shared_state.messages`.

### MODULE 3.8 — monitor/stats.py

```python
"""
monitor/stats.py — Real-time network statistics collection.
Uses a 60-second rolling window of per-second samples.
"""
import time
import threading
from collections import deque
import logging

logger = logging.getLogger(__name__)


class NetworkStatsCollector:
    def __init__(self):
        self._tick_sent    = 0
        self._tick_recv    = 0
        self._total_sent   = 0
        self._total_recv   = 0
        self._total_packets = 0
        self._counter_lock = threading.Lock()
        self._history = deque(maxlen=60)
        self._session_start = time.time()

        t = threading.Thread(target=self._run_ticks, daemon=True)
        t.start()

    def record_bytes(self, direction: str, count: int):
        """Called by TunnelManager on every send/receive. Thread-safe."""
        with self._counter_lock:
            if direction == 'send':
                self._tick_sent  += count
                self._total_sent += count
            else:
                self._tick_recv  += count
                self._total_recv += count
            self._total_packets += 1

    def _run_ticks(self):
        while True:
            time.sleep(1.0)
            ts = time.time()
            with self._counter_lock:
                sent = self._tick_sent
                recv = self._tick_recv
                self._tick_sent = 0
                self._tick_recv = 0
            self._history.append({
                'timestamp':    ts,
                'upload_bps':   sent,
                'download_bps': recv,
            })

    def get_bandwidth_series(self) -> dict:
        history = list(self._history)
        return {
            'timestamps':   [h['timestamp']    for h in history],
            'upload_bps':   [h['upload_bps']   for h in history],
            'download_bps': [h['download_bps'] for h in history],
        }

    def get_totals(self) -> dict:
        with self._counter_lock:
            return {
                'total_sent':     self._total_sent,
                'total_received': self._total_recv,
                'total_packets':  self._total_packets,
                'session_duration': time.time() - self._session_start,
            }

    def measure_latency(self, node_id: str, tunnel_manager) -> float:
        """Send PING, block until PONG, return RTT in milliseconds."""
        from network.protocol import PacketType
        import time
        event = threading.Event()
        start = [0.0]

        def on_pong(nid, _payload):
            if nid == node_id:
                event.set()

        tunnel_manager.on_pong = on_pong
        start[0] = time.time()
        tunnel_manager.send(node_id, PacketType.PING, b'')
        if event.wait(timeout=5.0):
            return (time.time() - start[0]) * 1000.0
        return -1.0  # Timeout
```

### MODULE 3.9 — shared/state.py

```python
"""
shared/state.py — Thread-safe shared state bridge between backend and Streamlit GUI.
Import the singleton: from shared.state import shared_state
"""
import threading
import time
from collections import deque
from typing import Optional


class SharedState:
    def __init__(self):
        # Connection
        self.is_connected     = False
        self.server_node_id   = None
        self.own_node_id      = None
        self.own_username     = "Unknown"
        self.session_start    = 0.0

        # Clients/peers — key=node_id, value=display dict (no keys)
        self.clients      = {}
        self.clients_lock = threading.Lock()

        # Bandwidth
        self.bandwidth_history = deque(maxlen=60)
        self.bandwidth_lock    = threading.Lock()

        # Messages
        self.messages      = deque(maxlen=500)
        self.messages_lock = threading.Lock()

        # Transfers — key=transfer_id, value=status dict
        self.transfers      = {}
        self.transfers_lock = threading.Lock()

        # Blockchain
        self.blockchain_blocks        = []
        self.blockchain_lock          = threading.Lock()
        self.blockchain_valid         = True
        self.blockchain_last_verified = 0.0

        # Event log
        self.event_log  = deque(maxlen=100)
        self.event_lock = threading.Lock()

        # Totals
        self.total_bytes_sent     = 0
        self.total_bytes_received = 0
        self.stats_lock           = threading.Lock()

    def log_event(self, level: str, message: str):
        with self.event_lock:
            self.event_log.append({
                'timestamp': time.time(),
                'level':     level,
                'message':   message,
            })

    def update_bandwidth(self, upload_bps: int, download_bps: int):
        with self.bandwidth_lock:
            self.bandwidth_history.append({
                'timestamp':    time.time(),
                'upload_bps':   upload_bps,
                'download_bps': download_bps,
            })

    def get_bandwidth_series(self) -> dict:
        with self.bandwidth_lock:
            h = list(self.bandwidth_history)
        return {
            'timestamps':   [x['timestamp']    for x in h],
            'upload_bps':   [x['upload_bps']   for x in h],
            'download_bps': [x['download_bps'] for x in h],
        }

    def update_blockchain(self, blocks: list, is_valid: bool):
        with self.blockchain_lock:
            self.blockchain_blocks        = blocks
            self.blockchain_valid         = is_valid
            self.blockchain_last_verified = time.time()

    def add_message(self, msg: dict):
        with self.messages_lock:
            self.messages.append(msg)

    def update_transfer(self, transfer_id: str, status: dict):
        with self.transfers_lock:
            self.transfers[transfer_id] = status

    def get_clients_snapshot(self) -> dict:
        with self.clients_lock:
            return dict(self.clients)


# Module-level singleton — import this everywhere
shared_state = SharedState()
```

---

## PHASE 4 — SERVER ENTRY POINT (aegiscrypt_server.py)

**Complete startup sequence:**

```python
"""
aegiscrypt_server.py — AegisCrypt Server Entry Point
"""
import json
import logging
import logging.handlers
import sys
import os
import time
import threading
import subprocess
from pathlib import Path

from crypto.kem import QuantumKeyExchange
from crypto.symmetric import AESCipher, AuthenticationError
from blockchain.ledger import BlockchainLedger
from network.tunnel import TunnelManager
from network.protocol import PacketType, ControlType, recv_packet, send_packet_raw, BROADCAST_NODE_ID
from network.file_transfer import FileTransferEngine
from network.messaging import MessagingEngine
from monitor.stats import NetworkStatsCollector
from shared.state import shared_state

def main():
    # 1. Load config
    config_path = Path('config/server.json')
    with open(config_path) as f:
        config = json.load(f)

    # 2. Configure logging
    log_dir = Path(config['log_file']).parent
    log_dir.mkdir(parents=True, exist_ok=True)
    handler = logging.handlers.RotatingFileHandler(
        config['log_file'], maxBytes=10*1024*1024, backupCount=5
    )
    logging.basicConfig(
        level=getattr(logging, config['log_level'], logging.INFO),
        format='%(asctime)s %(name)s %(levelname)s %(message)s',
        handlers=[handler, logging.StreamHandler(sys.stdout)]
    )
    logger = logging.getLogger('aegiscrypt.server')
    logger.info("AegisCrypt Server starting...")

    # 3. Generate server ML-KEM keypair
    kem = QuantumKeyExchange()
    server_pub, server_priv = kem.generate_keypair()
    server_node_id = kem.compute_node_id(server_pub)
    logger.info(f"Server Node ID: {server_node_id}")
    shared_state.own_node_id   = server_node_id
    shared_state.server_node_id = server_node_id

    # 4. Initialize blockchain
    ledger = BlockchainLedger(
        json_path=config['blockchain_json_path'],
        db_path=config['blockchain_db_path']
    )

    # 5. Genesis or verify
    if ledger.get_length() == 0:
        ledger.create_genesis_block(server_node_id, server_pub)
        logger.info("Fresh blockchain initialized with genesis block.")
    else:
        valid, msg = ledger.verify_chain()
        if not valid:
            logger.critical(f"BLOCKCHAIN INTEGRITY FAILURE: {msg}. Halting.")
            sys.exit(1)
        logger.info(f"Blockchain verified: {msg}")

    shared_state.update_blockchain(ledger.get_all_blocks(), True)

    # 6. Transfer route table: transfer_id -> (sender_node_id, dest_node_id)
    transfer_routes = {}
    transfer_routes_lock = threading.Lock()

    # 7. Initialize subsystems
    stats      = NetworkStatsCollector()
    messaging  = MessagingEngine(config)
    file_engine = FileTransferEngine(config)

    # 8. Callbacks
    def on_client_connect(node_id, username, public_key, ip):
        kv = ledger.get_key_version(node_id)
        key_version = kv + 1 if ledger.get_public_key(node_id) else 0
        block = ledger.add_block(node_id, public_key, node_type='CLIENT', key_version=key_version)
        with shared_state.clients_lock:
            shared_state.clients[node_id] = {
                'node_id': node_id, 'username': username, 'ip': ip,
                'connection_time': time.time(), 'block_index': block.block_index,
                'bytes_sent': 0, 'bytes_received': 0
            }
        shared_state.update_blockchain(ledger.get_all_blocks(), True)
        shared_state.log_event('INFO', f"Connected: {username} ({node_id[:12]}...)")
        # Broadcast updated client list to all clients
        _broadcast_client_list()
        # Broadcast new blockchain block to all clients
        import json as _json
        tunnel.broadcast(PacketType.BLOCKCHAIN_SYNC, ledger.serialize_for_sync().encode())

    def on_client_disconnect(node_id):
        with shared_state.clients_lock:
            info = shared_state.clients.pop(node_id, {})
        shared_state.log_event('INFO', f"Disconnected: {info.get('username', '?')} ({node_id[:12]}...)")
        _broadcast_client_list()

    def _broadcast_client_list():
        import json as _json
        with shared_state.clients_lock:
            client_list = [
                {'node_id': v['node_id'], 'username': v['username'],
                 'ip': v['ip'], 'connection_time': v['connection_time']}
                for v in shared_state.clients.values()
            ]
        payload = _json.dumps(client_list).encode()
        tunnel.broadcast(PacketType.CLIENT_LIST, payload)

    def on_message(sender_node_id, payload):
        import json as _json
        try:
            msg = _json.loads(payload.decode())
            dest = msg.get('destination_node_id', '')
            if dest == BROADCAST_NODE_ID or dest.startswith('BROADCAST'):
                tunnel.broadcast(PacketType.MESSAGE, payload, exclude_node_id=sender_node_id)
            else:
                tunnel.send(dest, PacketType.MESSAGE, payload)
        except Exception as e:
            logger.error(f"Message routing error: {e}")

    def on_file_header(sender_node_id, payload):
        import json as _json
        try:
            header = _json.loads(payload.decode())
            tid  = header['transfer_id']
            dest = header['destination_node_id']
            with transfer_routes_lock:
                transfer_routes[tid] = (sender_node_id, dest)
            tunnel.send(dest, PacketType.FILE_HEADER, payload)
        except Exception as e:
            logger.error(f"FILE_HEADER routing error: {e}")

    def on_file_chunk(sender_node_id, payload):
        tid = payload[:36].decode('utf-8', errors='ignore')
        with transfer_routes_lock:
            route = transfer_routes.get(tid)
        if route:
            _, dest = route
            tunnel.send(dest, PacketType.FILE_CHUNK, payload)

    def on_file_ack(sender_node_id, payload):
        import json as _json
        try:
            ack = _json.loads(payload.decode())
            tid = ack['transfer_id']
            with transfer_routes_lock:
                route = transfer_routes.pop(tid, None)
            if route:
                original_sender, _ = route
                tunnel.send(original_sender, PacketType.FILE_ACK, payload)
        except Exception as e:
            logger.error(f"FILE_ACK routing error: {e}")

    def on_control(sender_node_id, payload):
        logger.info(f"Control packet from {sender_node_id[:12]}: {payload.hex()}")

    # 9. Initialize TunnelManager
    tunnel = TunnelManager(
        kem=kem,
        server_public_key=server_pub,
        server_private_key=server_priv,
        server_node_id=server_node_id,
        config=config,
        stats_collector=stats,
        mode='server'
    )
    tunnel.on_client_connect    = on_client_connect
    tunnel.on_client_disconnect = on_client_disconnect
    tunnel.on_message           = on_message
    tunnel.on_file_header       = on_file_header
    tunnel.on_file_chunk        = on_file_chunk
    tunnel.on_file_ack          = on_file_ack
    tunnel.on_control           = on_control

    # 10. Start server in background thread
    server_thread = threading.Thread(
        target=tunnel.start_server,
        args=(config['host'], config['port']),
        daemon=True
    )
    server_thread.start()
    logger.info(f"Listening on {config['host']}:{config['port']}")

    # 11. Periodic blockchain integrity verification
    def _verify_loop():
        while True:
            time.sleep(config['blockchain_verify_interval_seconds'])
            valid, msg = ledger.verify_chain()
            shared_state.blockchain_valid = valid
            shared_state.blockchain_last_verified = time.time()
            if not valid:
                shared_state.log_event('CRITICAL', f"Blockchain tampered: {msg}")
                logger.critical(f"BLOCKCHAIN TAMPERED: {msg}")

    threading.Thread(target=_verify_loop, daemon=True).start()

    # 12. Launch Streamlit dashboard
    dash_cmd = [
        sys.executable, '-m', 'streamlit', 'run',
        'gui/server_dashboard.py',
        '--server.port', str(config['dashboard_port']),
        '--server.headless', 'true'
    ]
    dashboard_proc = subprocess.Popen(dash_cmd)
    logger.info(f"Dashboard at http://localhost:{config['dashboard_port']}")

    # 13. Main loop
    try:
        while True:
            time.sleep(1.0)
            # Update shared_state with latest stats
            totals = stats.get_totals()
            with shared_state.stats_lock:
                shared_state.total_bytes_sent     = totals['total_sent']
                shared_state.total_bytes_received = totals['total_received']
    except KeyboardInterrupt:
        logger.info("Server shutting down.")
        dashboard_proc.terminate()
        sys.exit(0)


if __name__ == '__main__':
    main()
```

---

## PHASE 5 — CLIENT ENTRY POINT (aegiscrypt_client.py)

Follow the same pattern as the server. Key differences:
- Generate a new ML-KEM keypair on every startup.
- Call `tunnel.connect_to_server(host, port)` instead of `tunnel.start_server()`.
- After connection: trigger blockchain sync by sending own public key and receiving the current chain.
- Receive CLIENT_LIST from server and update `shared_state.clients`.
- Handle BLOCKCHAIN_SYNC packets by calling `ledger.merge_from_sync(payload.decode())`.
- Reconnection: wrap `connect_to_server()` in the exponential backoff loop:

```python
def connect_with_retry(tunnel, host, port, max_attempts=10):
    delay = 1.0
    for attempt in range(max_attempts):
        try:
            if tunnel.connect_to_server(host, port):
                return True
        except Exception as e:
            logger.warning(f"Attempt {attempt+1}/{max_attempts} failed: {e}")
        time.sleep(delay)
        delay = min(delay * 2, 60.0)
    return False
```

Streamlit client dashboard launched on `config['dashboard_port']` (default 8502) to avoid port collision with server.

---

## PHASE 6 — CONFIGURATION FILES

### config/server.json
```json
{
    "host": "0.0.0.0",
    "port": 5555,
    "max_clients": 50,
    "key_rotation_interval_seconds": 3600,
    "file_transfer_workers": 4,
    "heartbeat_interval_seconds": 30,
    "heartbeat_timeout_seconds": 10,
    "blockchain_verify_interval_seconds": 60,
    "blockchain_json_path": "data/blockchain_server.json",
    "blockchain_db_path": "data/blockchain_server.db",
    "log_file": "logs/server.log",
    "log_level": "INFO",
    "dashboard_port": 8501
}
```

### config/client.json
```json
{
    "server_host": "127.0.0.1",
    "server_port": 5555,
    "username": "AegisCrypt User",
    "auto_accept_files": true,
    "downloads_dir": "downloads",
    "file_transfer_workers": 4,
    "key_rotation_interval_seconds": 3600,
    "reconnect_max_attempts": 10,
    "blockchain_json_path": "data/blockchain_client.json",
    "blockchain_db_path": "data/blockchain_client.db",
    "messages_db_path": "data/messages.db",
    "log_file": "logs/client.log",
    "log_level": "INFO",
    "dashboard_port": 8502
}
```

---

## PHASE 7 — STARTUP SCRIPTS

### start_server.sh
```bash
#!/bin/bash
set -e
cd "$(dirname "$0")"
python verify_env.py || exit 1
mkdir -p data logs downloads
python aegiscrypt_server.py
```

### start_server.bat
```bat
@echo off
cd /d "%~dp0"
python verify_env.py || exit /b 1
if not exist data mkdir data
if not exist logs mkdir logs
if not exist downloads mkdir downloads
python aegiscrypt_server.py
```

Apply same pattern for `start_client.sh` and `start_client.bat`.

---

## PHASE 8 — GUI (lowest priority, implement after core is verified)

### gui/components.py
Define `DARK_THEME_CSS` constant with:
- `@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono&display=swap');`
- `.stApp { background-color: #0A0F1E; font-family: 'Inter', sans-serif; }`
- Card: `background: #111827; border-radius: 8px; box-shadow: 0 4px 24px rgba(0,168,204,0.08);`
- Pulsing badge: `@keyframes pulse { 0%,100% { box-shadow: 0 0 0 0 rgba(0,230,118,0.4); } 50% { box-shadow: 0 0 0 10px rgba(0,230,118,0); } }`
- Accent: `#00A8CC`. Success: `#00E676`. Error: `#FF5252`. Text: `#E0E6F0`.

### gui/server_dashboard.py
```python
from streamlit_autorefresh import st_autorefresh
from shared.state import shared_state
from gui.components import DARK_THEME_CSS
import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import time

st.set_page_config(page_title="AegisCrypt Server", layout="wide", page_icon="🔐")
st.markdown(f"<style>{DARK_THEME_CSS}</style>", unsafe_allow_html=True)
st_autorefresh(interval=2000, key="srv_refresh")

page = st.sidebar.radio("Navigation", ["Dashboard", "Clients", "Blockchain", "Analytics", "Security"])

if page == "Dashboard":
    st.title("AegisCrypt — Server Dashboard")
    col1, col2, col3, col4 = st.columns(4)
    with shared_state.clients_lock:
        n_clients = len(shared_state.clients)
    with shared_state.stats_lock:
        tb = shared_state.total_bytes_sent + shared_state.total_bytes_received
    col1.metric("Connected Clients", n_clients)
    col2.metric("Total Bytes", f"{tb/1e6:.1f} MB")
    col3.metric("Blockchain Blocks", shared_state.get_length() if hasattr(shared_state, 'get_length') else len(shared_state.blockchain_blocks))
    col4.metric("Chain Integrity", "✅ VALID" if shared_state.blockchain_valid else "❌ TAMPERED")
    
    # Bandwidth chart
    bw = shared_state.get_bandwidth_series()
    if bw['timestamps']:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=bw['timestamps'], y=[b/1024 for b in bw['upload_bps']], name='Upload KB/s', line=dict(color='#00A8CC')))
        fig.add_trace(go.Scatter(x=bw['timestamps'], y=[b/1024 for b in bw['download_bps']], name='Download KB/s', line=dict(color='#00E676')))
        fig.update_layout(paper_bgcolor='#111827', plot_bgcolor='#111827', font_color='#E0E6F0',
                          title='Live Bandwidth', height=300, margin=dict(l=20,r=20,t=40,b=20))
        st.plotly_chart(fig, use_container_width=True)

elif page == "Clients":
    st.title("Connected Clients")
    clients = shared_state.get_clients_snapshot()
    if clients:
        df = pd.DataFrame(clients.values())
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No clients connected.")

elif page == "Blockchain":
    st.title("Blockchain Ledger")
    valid = shared_state.blockchain_valid
    st.success("✅ Chain Integrity: VALID") if valid else st.error("❌ Chain TAMPERED")
    blocks = shared_state.blockchain_blocks
    if blocks:
        rows = [{'#': b.block_index if hasattr(b,'block_index') else b['block_index'],
                 'Node': str(b.node_id if hasattr(b,'node_id') else b['node_id'])[:16]+'...',
                 'Type': b.node_type if hasattr(b,'node_type') else b['node_type'],
                 'Hash': str(b.block_hash if hasattr(b,'block_hash') else b['block_hash'])[:16]+'...'} for b in blocks]
        st.dataframe(pd.DataFrame(rows), use_container_width=True)

elif page == "Analytics":
    st.title("Network Analytics")
    bw = shared_state.get_bandwidth_series()
    if bw['timestamps']:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=bw['timestamps'], y=bw['upload_bps'], name='Upload bps', fill='tozeroy'))
        fig.add_trace(go.Scatter(x=bw['timestamps'], y=bw['download_bps'], name='Download bps', fill='tozeroy'))
        fig.update_layout(paper_bgcolor='#111827', plot_bgcolor='#111827', font_color='#E0E6F0')
        st.plotly_chart(fig, use_container_width=True)

elif page == "Security":
    st.title("Security Status")
    st.info("🔐 ML-KEM-768 — ACTIVE")
    st.info("🔒 AES-256-GCM — ACTIVE")
    st.info("🔗 SHA3-256 Blockchain — ACTIVE")
    with shared_state.event_lock:
        events = list(shared_state.event_log)
    if events:
        st.subheader("Event Log")
        df = pd.DataFrame(events)
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='s')
        st.dataframe(df, use_container_width=True)
```

### gui/client_dashboard.py
Apply the same structure with pages: Home, Peers, Messages, Files, Monitor.
- Home: large connection badge, session duration counter, encryption details.
- Peers: `st.columns()` grid of peer cards with Message / Send File actions.
- Messages: `st.text_area` + `st.selectbox` for destination + Send button + chat history display.
- Files: `st.file_uploader(accept_multiple_files=True)` + destination multiselect + active transfers with `st.progress()` + history table.
- Monitor: Plotly bandwidth chart + latency `st.metric` + blockchain status card.

All pages read exclusively from `shared_state`. Never create sockets or crypto objects inside Streamlit files.

---

## PHASE 9 — CROSS-PLATFORM CHECKLIST

Before finishing, verify every item:

- [ ] All file paths use `pathlib.Path` — no hardcoded `/` or `\\` separators
- [ ] `os.replace()` used for all atomic file writes (works on both Windows and macOS)
- [ ] No `fcntl` anywhere (Linux/macOS only — breaks Windows)
- [ ] Socket timeouts: `sock.settimeout(30)` before every blocking recv
- [ ] All threads: `daemon=True`
- [ ] Streamlit launched via `[sys.executable, '-m', 'streamlit', 'run', ...]`
- [ ] `downloads/`, `data/`, `logs/` created with `Path.mkdir(parents=True, exist_ok=True)`
- [ ] `socket.sendall()` everywhere — never `socket.send()`
- [ ] `recv_exact()` helper used everywhere — never bare `socket.recv(n)`
- [ ] Per-connection send_lock used on every write to a client socket

---

## PHASE 10 — CRITICAL ERRORS TO AVOID

**Do not make these mistakes:**

1. **Never reuse oqs.KeyEncapsulation instances** — create fresh instance per operation.
2. **Never reuse a GCM nonce for the same key** — `os.urandom(12)` per packet.
3. **Never call AESCipher.decrypt() without handling AuthenticationError.**
4. **Never store private_key to disk** — memory only, for session lifetime.
5. **Always use sha3_256 for blockchain** — not sha256.
6. **Always use socket.sendall()** — not socket.send().
7. **Always use recv_exact()** — not bare socket.recv(n).
8. **Always hold per-client send_lock before writing to a client socket.**
9. **Always hold self._lock before modifying self._chain in BlockchainLedger.**
10. **Never put sockets, threads, or keys in st.session_state.**
11. **Never import the server/client entry point inside Streamlit — use shared_state only.**
12. **Always call ledger.verify_chain() on startup and halt on failure.**
13. **The JSON atomic write must use os.replace() — not shutil.move() or file write in place.**
14. **File chunks must be sent as binary — not JSON — for performance.**
15. **The handshake must produce the SAME session_secret on both sides** — if not, all subsequent decryptions will fail with AuthenticationError. Add a HANDSHAKE_COMPLETE echo step to catch this early.

---

## DELIVERY CHECKLIST

**The implementation is complete when ALL of these pass:**

**Environment:**
- [ ] `python verify_env.py` passes all checks on Windows and macOS

**Core:**
- [ ] Server starts, creates genesis block, listens on port 5555 — no exceptions
- [ ] Client connects to server, completes ML-KEM handshake — tunnel active, no exceptions
- [ ] `ledger.verify_chain()` returns `(True, ...)` after fresh start
- [ ] `ledger.verify_chain()` returns `(False, ...)` after any block is manually tampered
- [ ] Text message from Client A reaches Client B via server routing
- [ ] 10 MB file transfer completes with SHA3-256 integrity verified
- [ ] 500 MB file transfer completes with no memory errors
- [ ] Three clients connected simultaneously can all message each other
- [ ] Client A sends same file to Client B and Client C simultaneously (parallel transfers work)
- [ ] Server heartbeat removes dead client within 40 seconds
- [ ] Exponential backoff reconnection works after server restart

**GUI:**
- [ ] Server dashboard launches and shows live client count
- [ ] Client dashboard shows CONNECTED status after successful handshake
- [ ] Bandwidth chart shows live data updating every second
- [ ] File transfer progress bar updates in real-time
