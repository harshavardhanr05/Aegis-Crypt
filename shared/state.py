"""
shared/state.py — Thread-safe shared state bridge with file-based persistence.
Syncs critical status between backend and separate Streamlit processes.
"""
import threading
import time
import json
import os
from collections import deque
from typing import Optional
from pathlib import Path


class CommandBridge:
    """Handles GUI-to-Backend commands via JSON file."""
    def __init__(self, path: str):
        self.path = Path(path)
        self.lock = threading.Lock()

    def add_command(self, cmd_type: str, data: dict):
        with self.lock:
            commands = self._load()
            commands.append({
                'id': str(time.time()),
                'type': cmd_type,
                'data': data,
                'timestamp': time.time()
            })
            self._save(commands)

    def pop_commands(self) -> list:
        with self.lock:
            commands = self._load()
            if commands:
                self._save([])
            return commands

    def _load(self) -> list:
        if not self.path.exists():
            return []
        try:
            with open(self.path, 'r') as f:
                return json.load(f)
        except:
            return []

    def _save(self, commands: list):
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.path.with_suffix('.tmp')
            with open(tmp, 'w') as f:
                json.dump(commands, f)
            os.replace(str(tmp), str(self.path))
        except:
            pass


class SharedState:
    def __init__(self):
        # Connection
        self.is_connected     = False
        self.server_node_id   = None
        self.own_node_id      = None
        self.own_username     = "Unknown"
        self.session_start    = 0.0

        # Clients/peers
        self.clients      = {}
        self.clients_lock = threading.Lock()

        # Bandwidth
        self.bandwidth_history = deque(maxlen=60)
        self.bandwidth_lock    = threading.Lock()

        # Messages
        self.messages      = deque(maxlen=500)
        self.messages_lock = threading.Lock()

        # Transfers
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

        # Exchanges (Server routing monitor)
        self.exchanges      = deque(maxlen=1000)
        self.exchanges_lock = threading.Lock()

        # Sync File
        self._sync_file = Path("data/shared_state.json")
        self._sync_file.parent.mkdir(parents=True, exist_ok=True)
        self._last_sync = 0.0
        
        # Command Bridges
        self.command_bridge = CommandBridge("data/client_commands.json")
        self.server_command_bridge = CommandBridge("data/server_commands.json")

    def set_sync_file(self, path: str):
        """Set custom path for state synchronization."""
        self._sync_file = Path(path)
        self._sync_file.parent.mkdir(parents=True, exist_ok=True)

    def set_command_bridge_file(self, path: str, side: str = 'client'):
        """Set custom path for command bridge."""
        if side == 'server':
            self.server_command_bridge = CommandBridge(path)
        else:
            self.command_bridge = CommandBridge(path)

    def load_sync(self):
        """Read state from common JSON file (called by GUI)."""
        if not self._sync_file.exists():
            return
        
        # throttle loads
        if time.time() - self._last_sync < 1.0:
            return

        try:
            with open(self._sync_file, 'r') as f:
                data = json.load(f)
                self.is_connected = data.get('is_connected', False)
                self.own_node_id = data.get('own_node_id')
                self.server_node_id = data.get('server_node_id')
                self.own_username = data.get('own_username', 'Unknown')
                self.total_bytes_sent = data.get('total_bytes_sent', 0)
                self.total_bytes_received = data.get('total_bytes_received', 0)
                self.blockchain_valid = data.get('blockchain_valid', True)
                self.blockchain_blocks = data.get('blockchain_blocks', [])
                self.transfers = data.get('transfers', {})
                
                with self.messages_lock:
                    self.messages = deque(data.get('messages', []), maxlen=500)
                
                with self.clients_lock:
                    self.clients = data.get('clients', {})
                
                with self.exchanges_lock:
                    self.exchanges = deque(data.get('exchanges', []), maxlen=1000)
                
                with self.bandwidth_lock:
                    hist = data.get('bandwidth_history', [])
                    self.bandwidth_history = deque(hist, maxlen=60)
                
                # Note: bandwidth history and messages are kept in DB or local memory
                # as they are larger/more frequent.
                self._last_sync = time.time()
        except:
            pass

    def save_sync(self):
        """Write state to common JSON file (called by Backend)."""
        data = {
            'is_connected': self.is_connected,
            'own_node_id': self.own_node_id,
            'server_node_id': self.server_node_id,
            'own_username': self.own_username,
            'total_bytes_sent': self.total_bytes_sent,
            'total_bytes_received': self.total_bytes_received,
            'blockchain_valid': self.blockchain_valid,
            'blockchain_blocks': [b.to_dict() if hasattr(b, 'to_dict') else b for b in self.blockchain_blocks],
            'messages': list(self.messages),
            'transfers': self.transfers,
            'clients': self.clients,
            'exchanges': list(self.exchanges),
            'bandwidth_history': list(self.bandwidth_history),
            'timestamp': time.time()
        }
        try:
            tmp = self._sync_file.with_suffix('.tmp')
            with open(tmp, 'w') as f:
                json.dump(data, f)
            os.replace(str(tmp), str(self._sync_file))
        except:
            pass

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
            if transfer_id in self.transfers:
                self.transfers[transfer_id].update(status)
            else:
                self.transfers[transfer_id] = status

    def add_exchange(self, sender_id: str, dest_id: str, type: str, size: int, details: str = ""):
        with self.exchanges_lock:
            self.exchanges.append({
                'timestamp': time.time(),
                'sender_id': sender_id,
                'dest_id': dest_id,
                'type': type,
                'size': size,
                'details': details
            })

    def get_clients_snapshot(self) -> dict:
        with self.clients_lock:
            return dict(self.clients)


# Module-level singleton
shared_state = SharedState()
