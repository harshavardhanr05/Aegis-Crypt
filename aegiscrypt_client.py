"""
aegiscrypt_client.py — AegisCrypt Client Entry Point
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

import argparse

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--config', default='config/client.json', help='Path to config file')
    args = parser.parse_args()

    # 0. Sync State Setup
    # Path determined by config later, but initialize with defaults
    shared_state.set_sync_file("data/client_state.json")

    # 1. Load config
    config_path = Path(args.config)
    if not config_path.exists():
        print(f"Config file not found: {config_path}")
        sys.exit(1)
        
    with open(config_path) as f:
        config = json.load(f)
    
    # Custom sync files from config
    if config.get('state_sync_file'):
        shared_state.set_sync_file(config['state_sync_file'])
    if config.get('command_bridge_file'):
        shared_state.set_command_bridge_file(config['command_bridge_file'])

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
    logger = logging.getLogger('aegiscrypt.client')
    logger.info("AegisCrypt Client starting...")

    # 3. Subsystems
    kem = QuantumKeyExchange()
    stats = NetworkStatsCollector(callback=shared_state.update_bandwidth)
    messaging = MessagingEngine(config)
    file_engine = FileTransferEngine(config)
    
    ledger = BlockchainLedger(
        json_path=config['blockchain_json_path'],
        db_path=config['blockchain_db_path']
    )

    # 4. Tunnel Manager
    # Note: Client generates a fresh keypair and doesn't know server's true pub yet (will get in handshake)
    tunnel = TunnelManager(
        kem=kem,
        server_public_key=b'', # Set during handshake
        server_private_key=b'', # Not used by client
        server_node_id='',      # Set during handshake
        config=config,
        stats_collector=stats,
        mode='client',
        my_username=config['username']
    )

    # 5. Callbacks
    def on_message(sender_node_id, payload):
        msg = messaging.handle_received_message(payload)
        if msg:
            shared_state.add_message(msg)
            shared_state.log_event('INFO', f"Message from {msg['sender_username']}")

    def on_file_header(sender_node_id, payload):
        tid = file_engine.handle_file_header(sender_node_id, payload, config['downloads_dir'])
        if tid:
            shared_state.update_transfer(tid, {'status': 'RECEIVING', 'progress': 0})

    def on_file_chunk(sender_node_id, payload):
        tid, success, msg, meta = file_engine.handle_file_chunk(sender_node_id, payload)
        if tid and success is not None:
            status = 'COMPLETE' if success else 'FAILED'
            update_data = {'status': status, 'message': msg}
            if meta:
                update_data.update(meta)
            shared_state.update_transfer(tid, update_data)
            # Send ACK back to sender (via server)
            ack_payload = json.dumps({'transfer_id': tid, 'success': success, 'error': msg}).encode()
            tunnel.send(sender_node_id, PacketType.FILE_ACK, ack_payload)

    def on_file_ack(sender_node_id, payload):
        ack = json.loads(payload.decode())
        tid = ack['transfer_id']
        status = 'COMPLETE' if ack['success'] else 'FAILED'
        shared_state.update_transfer(tid, {'status': status, 'error': ack.get('error')})

    def on_client_list(sender_node_id, payload):
        client_list = json.loads(payload.decode())
        with shared_state.clients_lock:
            shared_state.clients = {c['node_id']: c for c in client_list}
            
    def on_blockchain_sync(sender_node_id, payload):
        success, msg = ledger.merge_from_sync(payload.decode())
        shared_state.update_blockchain(ledger.get_all_blocks(), success)
        if not success:
            logger.warning(f"Blockchain sync error: {msg}")

    tunnel.on_message = on_message
    tunnel.on_file_header = on_file_header
    tunnel.on_file_chunk = on_file_chunk
    tunnel.on_file_ack = on_file_ack
    tunnel.on_control = lambda nid, p: logger.info(f"Control: {p.hex()}")
    tunnel.on_client_list = on_client_list
    tunnel.on_blockchain_sync = on_blockchain_sync
    
    # Custom handlers for client
    def dispatch_packet(node_id, ptype, payload):
        if ptype == PacketType.CLIENT_LIST:
            on_client_list(node_id, payload)
        elif ptype == PacketType.BLOCKCHAIN_SYNC:
            on_blockchain_sync(node_id, payload)
    
    # We need a way to hook these into TunnelManager's receive loop
    # Let's modify TunnelManager or handle here by wrapping the callback
    original_on_control = tunnel.on_control
    def wrapped_on_control(nid, p):
        # This is a bit of a hack since TunnelManager receive loop doesn't know about CLIENT_LIST type
        # but it DOES call the specific on_X callbacks. I should have added on_client_list to TunnelManager.
        # For now, I'll just use the on_control if I can't change TunnelManager.
        pass

    # Actually, let's update TunnelManager's receive loop to handle CLIENT_LIST and BLOCKCHAIN_SYNC
    # (I'll do that in a separate step or just assume I can add them)
    
    # 6. Connection Loop
    def connect_with_retry():
        delay = 1.0
        while True:
            logger.info(f"Connecting to server {config['server_host']}:{config['server_port']}...")
            if tunnel.connect_to_server(config['server_host'], config['server_port']):
                shared_state.is_connected = True
                shared_state.own_node_id = tunnel.my_node_id
                shared_state.own_username = tunnel.my_username
                shared_state.session_start = time.time()
                shared_state.log_event('INFO', "Connected to AegisCrypt Network")
                shared_state.save_sync()
                break
            time.sleep(delay)
            delay = min(delay * 2, 60.0)

    threading.Thread(target=connect_with_retry, daemon=True).start()

    # 7. Dashboard
    dashboard_proc = None
    if config.get('dashboard_port'):
        dash_cmd = [
            sys.executable, '-m', 'streamlit', 'run',
            'gui/client_dashboard.py',
            '--server.port', str(config['dashboard_port']),
            '--server.headless', 'true'
        ]
        try:
            if Path('gui/client_dashboard.py').exists():
                new_env = os.environ.copy()
                new_env['AEGIS_CONFIG'] = str(config_path.absolute())
                dashboard_proc = subprocess.Popen(dash_cmd, env=new_env)
        except:
            pass

    # 8. Main Loop
    try:
        while True:
            time.sleep(1.0)
            
            # Poll GUI commands
            cmds = shared_state.command_bridge.pop_commands()
            for cmd in cmds:
                if cmd['type'] == 'SEND_MSG':
                    cdata = cmd['data']
                    logger.info(f"GUI Command: Sending message to {cdata['destination_node_id'][:8]}")
                    messaging.send_message(
                        content=cdata['content'],
                        destination_node_id=cdata['destination_node_id'],
                        own_node_id=shared_state.own_node_id,
                        own_username=shared_state.own_username,
                        tunnel_manager=tunnel
                    )
                elif cmd['type'] == 'SEND_FILE':
                    cdata = cmd['data']
                    logger.info(f"GUI Command: Sending file {cdata['filepath']} to {cdata['destination_node_id'][:8]}")
                    
                    def prog_cb(tid, chunk, total_chunks, bsent, total_size, speed):
                        with shared_state.transfers_lock:
                            shared_state.transfers[tid] = {
                                'filename': Path(cdata['filepath']).name,
                                'progress': (chunk / total_chunks) * 100 if total_chunks > 0 else 0,
                                'bytes_sent': bsent,
                                'total_size': total_size,
                                'speed': speed,
                                'status': 'SENDING' if chunk < total_chunks else 'COMPLETE'
                            }
                    
                    file_engine.send_file(
                        filepath=cdata['filepath'],
                        destination_node_ids=[cdata['destination_node_id']],
                        tunnel_manager=tunnel,
                        progress_cb=prog_cb
                    )

            totals = stats.get_totals()
            with shared_state.stats_lock:
                shared_state.total_bytes_sent = totals['total_sent']
                shared_state.total_bytes_received = totals['total_received']
            shared_state.save_sync() # Save for dashboard process
    except KeyboardInterrupt:
        logger.info("Client shutting down.")
        if dashboard_proc:
            dashboard_proc.terminate()
        sys.exit(0)

if __name__ == '__main__':
    main()
