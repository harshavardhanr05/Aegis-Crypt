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
import struct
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
    # 0. Sync State Setup
    shared_state.set_sync_file("data/server_state.json")

    # 1. Load config
    config_path = Path('config/server.json')
    if not config_path.exists():
        print(f"Config file not found: {config_path}")
        sys.exit(1)
        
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
    # 7. Initialize SharedState globals
    shared_state.own_node_id   = server_node_id
    shared_state.set_sync_file("data/server_state.json")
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
    stats      = NetworkStatsCollector(callback=shared_state.update_bandwidth)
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
        
        # Broadcast updated client list and blockchain to all
        _broadcast_client_list()
        tunnel.broadcast(PacketType.BLOCKCHAIN_SYNC, ledger.serialize_for_sync().encode())

    def on_client_disconnect(node_id):
        with shared_state.clients_lock:
            info = shared_state.clients.pop(node_id, {})
        shared_state.log_event('INFO', f"Disconnected: {info.get('username', '?')} ({node_id[:12]}...)")
        _broadcast_client_list()

    def _broadcast_client_list():
        with shared_state.clients_lock:
            client_list = [
                {'node_id': v['node_id'], 'username': v['username'],
                 'ip': v['ip'], 'connection_time': v['connection_time']}
                for v in shared_state.clients.values()
            ]
        payload = json.dumps(client_list).encode()
        tunnel.broadcast(PacketType.CLIENT_LIST, payload)

    def on_message(sender_node_id, payload):
        try:
            msg = json.loads(payload.decode())
            dest = msg.get('destination_node_id', '')
            
            # Log exchange
            content_snippet = msg.get('content', '')[:100]
            shared_state.add_exchange(sender_node_id, dest, 'TEXT', len(payload), content_snippet)
            
            if dest == BROADCAST_NODE_ID or dest.startswith('BROADCAST'):
                tunnel.broadcast(PacketType.MESSAGE, payload, exclude_node_id=sender_node_id)
            else:
                tunnel.send(dest, PacketType.MESSAGE, payload)
        except Exception as e:
            logger.error(f"Message routing error: {e}")

    def on_file_header(sender_node_id, payload):
        try:
            header = json.loads(payload.decode())
            tid  = header['transfer_id']
            dest = header['destination_node_id']
            
            # Log exchange
            shared_state.add_exchange(sender_node_id, dest, 'FILE_START', 
                                     header.get('total_size', 0), header.get('filename', 'Unknown'))
            
            with transfer_routes_lock:
                transfer_routes[tid] = (sender_node_id, dest)
            tunnel.send(dest, PacketType.FILE_HEADER, payload)
        except Exception as e:
            logger.error(f"FILE_HEADER routing error: {e}")

    def on_file_chunk(sender_node_id, payload):
        try:
            tid = payload[:36].decode('utf-8', errors='ignore')
            with transfer_routes_lock:
                route = transfer_routes.get(tid)
            if route:
                _, dest = route
                tunnel.send(dest, PacketType.FILE_CHUNK, payload)
        except Exception:
            pass

    def on_file_ack(sender_node_id, payload):
        try:
            ack = json.loads(payload.decode())
            tid = ack['transfer_id']
            success = ack.get('success', False)
            
            with transfer_routes_lock:
                route = transfer_routes.pop(tid, None)
            if route:
                original_sender, original_dest = route
                
                # Log exchange
                status_str = "SUCCESS" if success else f"FAILED: {ack.get('error','')}"
                shared_state.add_exchange(original_sender, original_dest, 'FILE_ACK', 0, status_str)
                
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
        mode='server',
        my_username='Server'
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
            time.sleep(config.get('blockchain_verify_interval_seconds', 60))
            valid, msg = ledger.verify_chain()
            shared_state.blockchain_valid = valid
            shared_state.blockchain_last_verified = time.time()
            if not valid:
                shared_state.log_event('CRITICAL', f"Blockchain tampered: {msg}")
                logger.critical(f"BLOCKCHAIN TAMPERED: {msg}")

    threading.Thread(target=_verify_loop, daemon=True).start()

    # 12. Launch Streamlit dashboard (optional, if port configured)
    dashboard_proc = None
    if config.get('dashboard_port'):
        dash_cmd = [
            sys.executable, '-m', 'streamlit', 'run',
            'gui/server_dashboard.py',
            '--server.port', str(config['dashboard_port']),
            '--server.headless', 'true'
        ]
        try:
            # Only if dashboard file exists
            if Path('gui/server_dashboard.py').exists():
                dashboard_proc = subprocess.Popen(dash_cmd)
                logger.info(f"Dashboard at http://localhost:{config['dashboard_port']}")
        except Exception as e:
            logger.warning(f"Could not start dashboard: {e}")

    # 13. Main loop
    try:
        while True:
            time.sleep(0.5)
            
            # Poll Server Commands (Admin Actions)
            cmds = shared_state.server_command_bridge.pop_commands()
            for cmd in cmds:
                if cmd['type'] == 'KICK_CLIENT':
                    target_nid = cmd['data'].get('node_id')
                    reason = cmd['data'].get('reason', 'Kicked by administrator')
                    
                    if target_nid and isinstance(target_nid, str):
                        logger.warning(f"Admin Action: Kicking {target_nid[:8]} - Reason: {reason}")
                        
                        # 1. Send CONTROL packet (KICK)
                        kick_payload = struct.pack('>B', ControlType.KICK) + reason.encode()
                        tunnel.send(target_nid, PacketType.CONTROL, kick_payload)
                        
                        # 2. Force close connection
                        tunnel._handle_disconnect(target_nid)
                        shared_state.log_event('WARNING', f"Kicked Node: {target_nid[:12]}")
                    else:
                        logger.error(f"Invalid target_nid for KICK command: {target_nid}")

            totals = stats.get_totals()
            with shared_state.stats_lock:
                shared_state.total_bytes_sent     = totals['total_sent']
                shared_state.total_bytes_received = totals['total_received']
            shared_state.save_sync() # Save for dashboard process
    except KeyboardInterrupt:
        logger.info("Server shutting down.")
        if dashboard_proc:
            dashboard_proc.terminate()
        sys.exit(0)

if __name__ == '__main__':
    main()
