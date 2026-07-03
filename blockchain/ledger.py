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
