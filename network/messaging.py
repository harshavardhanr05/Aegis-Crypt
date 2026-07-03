"""
network/messaging.py — AegisCrypt Persistent Encrypted Messaging Engine
Handles JSON-based message routing and local SQLite persistence.
"""
import json
import uuid
import time
import sqlite3
import logging
from pathlib import Path
from typing import Optional

from crypto.symmetric import AESCipher
from network.protocol import PacketType

logger = logging.getLogger(__name__)


class MessagingEngine:
    def __init__(self, config: dict):
        self.config = config
        self.db_path = Path(config.get('messages_db_path', 'data/messages.db'))
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        try:
            conn.execute('''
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
            ''')
            conn.commit()
        finally:
            conn.close()

    def send_message(self, content: str, destination_node_id: str,
                     own_node_id: str, own_username: str,
                     tunnel_manager) -> Optional[dict]:
        """
        Build, encrypt, send, and persist an outgoing message.
        """
        try:
            msg_id = str(uuid.uuid4())
            ts = time.time()
            
            msg_dict = {
                "message_id": msg_id,
                "sender_node_id": own_node_id,
                "sender_username": own_username,
                "destination_node_id": destination_node_id,
                "content": content,
                "timestamp": ts
            }
            
            payload = json.dumps(msg_dict).encode('utf-8')
            
            # Use current server_node_id if in client mode
            target_nid = destination_node_id
            if tunnel_manager.mode == 'client':
                target_nid = tunnel_manager.server_node_id

            if tunnel_manager.send(target_nid, PacketType.MESSAGE, payload):
                self.persist_message(msg_dict, 'SENT')
                return msg_dict
            else:
                logger.error(f"Failed to send message to {target_nid[:8]}")
        except Exception as e:
            logger.error(f"Error in send_message: {e}")
        return None

    def handle_received_message(self, payload: bytes) -> Optional[dict]:
        """
        Parse and persist a received message.
        """
        try:
            msg_dict = json.loads(payload.decode('utf-8'))
            self.persist_message(msg_dict, 'RECEIVED')
            return msg_dict
        except json.JSONDecodeError:
            logger.error("Failed to decode message JSON")
        except Exception as e:
            logger.error(f"Failed to handle received message: {e}")
        return None

    def persist_message(self, msg: dict, direction: str):
        try:
            with sqlite3.connect(self.db_path, timeout=10) as conn:
                conn.execute('''
                    INSERT INTO messages 
                    (message_id, sender_node_id, sender_username, direction, 
                     content, destination_node_id, timestamp)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (msg['message_id'], msg['sender_node_id'], msg['sender_username'],
                      direction, msg['content'], msg['destination_node_id'], msg['timestamp']))
                conn.commit()
            logger.debug(f"Message {direction} persisted: {msg['message_id'][:8]}")
        except sqlite3.Error as e:
            logger.error(f"Database error during persistence: {e}")
        except Exception as e:
            logger.error(f"Unexpected error in persist_message: {e}")

    def get_history(self, limit=100) -> list:
        try:
            with sqlite3.connect(self.db_path, timeout=5) as conn:
                conn.row_factory = sqlite3.Row
                rows = conn.execute(
                    'SELECT * FROM messages ORDER BY timestamp DESC LIMIT ?', (limit,)
                ).fetchall()
                return [dict(r) for r in reversed(rows)]
        except sqlite3.Error as e:
            logger.error(f"Database error in get_history: {e}")
            return []
