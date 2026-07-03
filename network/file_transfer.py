"""
network/file_transfer.py — AegisCrypt Chunked File Transfer Engine
Implements parallel, encrypted file transfers with SHA3-256 integrity checks.
"""
import os
import time
import json
import uuid
import struct
import hashlib
import logging
import threading
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from typing import Dict, Optional, Callable

from crypto.symmetric import AESCipher
from network.protocol import PacketType, CHUNK_SIZE

logger = logging.getLogger(__name__)


class FileTransferEngine:
    def __init__(self, config: dict):
        self.config = config
        self.executor = ThreadPoolExecutor(max_workers=config.get('file_transfer_workers', 4))
        
        # In-progress transfers: transfer_id -> info
        self._active_transfers: Dict[str, dict] = {}
        self._transfers_lock = threading.Lock()
        
        # Buffer for incoming files: transfer_id -> ChunkBuffer
        self._incoming_buffers: Dict[str, 'ChunkBuffer'] = {}
        self._incoming_lock = threading.Lock()

    def send_file(self, filepath: str, destination_node_ids: list, tunnel_manager, progress_cb: Optional[Callable] = None):
        """Submit file sending tasks to the executor."""
        for dest_id in destination_node_ids:
            transfer_id = str(uuid.uuid4())
            self.executor.submit(
                self._send_task,
                filepath, dest_id, transfer_id, tunnel_manager, progress_cb
            )

    def _send_task(self, filepath, dest_id, transfer_id, tunnel_manager, progress_cb):
        try:
            path = Path(filepath)
            if not path.exists():
                logger.error(f"File not found: {filepath}")
                return

            total_size = path.stat().st_size
            total_chunks = (total_size + CHUNK_SIZE - 1) // CHUNK_SIZE
            
            # Compute SHA3-256
            sha3 = hashlib.sha3_256()
            with open(path, 'rb') as f:
                while chunk := f.read(CHUNK_SIZE):
                    sha3.update(chunk)
            file_hash = sha3.hexdigest()
            
            # In client mode, we send to server for routing.
            # In server mode, we send to the specific client.
            target_nid = dest_id
            if tunnel_manager.mode == 'client':
                target_nid = tunnel_manager.server_node_id

            # Send FILE_HEADER
            header = {
                "transfer_id": transfer_id,
                "filename": path.name,
                "total_size": total_size,
                "total_chunks": total_chunks,
                "sha3_hash": file_hash,
                "sender_node_id": tunnel_manager.server_node_id if tunnel_manager.mode == 'server' else 'CLIENT', # Placeholder
                "destination_node_id": dest_id
            }
            tunnel_manager.send(target_nid, PacketType.FILE_HEADER, json.dumps(header).encode())

            # Send Chunks
            bytes_sent = 0
            start_time = time.time()
            with open(path, 'rb') as f:
                for chunk_idx in range(total_chunks):
                    chunk_data = f.read(CHUNK_SIZE)
                    
                    # [36 bytes: tid][8 bytes: idx][N bytes: data]
                    chunk_payload = (
                        transfer_id.encode('utf-8')[:36] +
                        struct.pack('>Q', chunk_idx) +
                        chunk_data
                    )
                    tunnel_manager.send(target_nid, PacketType.FILE_CHUNK, chunk_payload)
                    
                    bytes_sent += len(chunk_data)
                    elapsed = time.time() - start_time
                    speed = bytes_sent / elapsed if elapsed > 0 else 0
                    
                    if progress_cb:
                        progress_cb(transfer_id, chunk_idx + 1, total_chunks, bytes_sent, total_size, speed)

        except Exception as e:
            logger.error(f"File transfer {transfer_id} failed: {e}")

    def handle_file_header(self, sender_id, payload, downloads_dir):
        try:
            header = json.loads(payload.decode())
            tid = header['transfer_id']
            
            save_path = Path(downloads_dir) / header['filename']
            # Handle duplicate names
            if save_path.exists():
                stem = save_path.stem
                suffix = save_path.suffix
                save_path = Path(downloads_dir) / f"{stem}_{int(time.time())}{suffix}"

            buffer = ChunkBuffer(
                tid, header['total_chunks'], header['total_size'],
                header['sha3_hash'], save_path, sender_id
            )
            
            with self._incoming_lock:
                self._incoming_buffers[tid] = buffer
            
            logger.info(f"Incoming file: {header['filename']} ({header['total_size']} bytes) from {sender_id[:8]}")
            return tid
        except Exception as e:
            logger.error(f"Error handling file header: {e}")
            return None

    def handle_file_chunk(self, sender_id: str, payload: bytes):
        """Handle incoming file chunk."""
        try:
            tid = payload[:36].decode('utf-8')
            chunk_idx = struct.unpack('>Q', payload[36:44])[0]
            chunk_data = payload[44:]
            
            with self._incoming_lock:
                buffer = self._incoming_buffers.get(tid)
            
            if buffer:
                buffer.add_chunk(chunk_idx, chunk_data)
                if buffer.is_complete():
                    success, msg, meta = buffer.finalize()
                    with self._incoming_lock:
                        self._incoming_buffers.pop(tid, None)
                    return tid, success, msg, meta
            return tid, None, None, None
        except Exception as e:
            logger.error(f"Error handling file chunk: {e}")
            return None, False, str(e), None


class ChunkBuffer:
    """
    Handles reassembly of file chunks by writing them directly to a temporary file.
    This prevents memory exhaustion for large file transfers.
    """
    def __init__(self, transfer_id, total_chunks, total_size, expected_hash, save_path, sender_id):
        self.transfer_id = transfer_id
        self.total_chunks = total_chunks
        self.total_size = total_size
        self.expected_hash = expected_hash
        self.save_path = save_path
        self.temp_path = save_path.with_suffix('.part')
        self.sender_id = sender_id
        
        self.received_chunks = set()
        self.received_count = 0
        self.lock = threading.Lock()
        
        # Ensure directory exists and initialize temp file
        self.save_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.temp_path, 'wb') as f:
            # We don't necessarily need to pre-allocate, but we could if we wanted to
            pass

    def add_chunk(self, index, data):
        with self.lock:
            if index not in self.received_chunks:
                try:
                    with open(self.temp_path, 'r+b') as f:
                        f.seek(index * CHUNK_SIZE)
                        f.write(data)
                    self.received_chunks.add(index)
                    self.received_count += 1
                except Exception as e:
                    logger.error(f"Failed to write chunk {index} for {self.transfer_id}: {e}")

    def is_complete(self) -> bool:
        with self.lock:
            return self.received_count == self.total_chunks

    def finalize(self) -> tuple:
        """
        Verify the integrity of the completed file and move it to the final destination.
        Returns: (success, message, metadata)
        """
        try:
            if not self.is_complete():
                return False, "Transfer incomplete", None

            # Compute SHA3-256 of the temp file
            sha3 = hashlib.sha3_256()
            with open(self.temp_path, 'rb') as f:
                while chunk := f.read(CHUNK_SIZE):
                    sha3.update(chunk)
            
            actual_hash = sha3.hexdigest()
            metadata = {
                "filepath": str(self.save_path.absolute()),
                "actual_hash": actual_hash,
                "expected_hash": self.expected_hash,
                "filename": self.save_path.name
            }

            if actual_hash == self.expected_hash:
                os.replace(self.temp_path, self.save_path)
                logger.info(f"File transfer SUCCESS: {self.save_path.name}")
                return True, "SUCCESS", metadata
            else:
                logger.error(f"Integrity check FAILED for {self.save_path.name}")
                if self.temp_path.exists():
                    self.temp_path.unlink()
                return False, "INTEGRITY_FAILURE", metadata
        except Exception as e:
            logger.error(f"Finalization failed for {self.transfer_id}: {e}")
            return False, str(e), None
