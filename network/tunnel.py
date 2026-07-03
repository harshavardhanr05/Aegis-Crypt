"""
network/tunnel.py — AegisCrypt VPN Tunnel Manager
Manages encrypted TCP socket connections, handshakes, and packet routing.
"""
import socket
import threading
import time
import logging
import json
import os
import hashlib
from typing import Dict, Optional, Callable

from crypto.kem import QuantumKeyExchange
from crypto.symmetric import AESCipher, AuthenticationError
from network.protocol import (
    PacketType, ControlType, ErrorCode,
    recv_packet, send_packet_raw, BROADCAST_NODE_ID
)

logger = logging.getLogger(__name__)


class TunnelManager:
    """
    Manages the lifecycle of encrypted tunnels.
    Handles the ML-KEM handshake for both server and client modes.
    """

    def __init__(self, kem: QuantumKeyExchange, server_public_key: bytes,
                 server_private_key: bytes, server_node_id: str,
                 config: dict, stats_collector, mode: str = 'server',
                 my_username: str = None):
        self.kem = kem
        self.server_public_key = server_public_key
        self.server_private_key = server_private_key
        self.server_node_id = server_node_id
        self.config = config
        self.stats = stats_collector
        self.mode = mode

        # dict: node_id -> client_info_dict
        self._clients: Dict[str, dict] = {}
        self._clients_lock = threading.Lock()

        self.my_node_id = server_node_id if mode == 'server' else None
        self.my_username = my_username or (f"Node_{server_node_id[:8]}" if server_node_id else "Unknown")

        # Callbacks
        self.on_client_connect: Optional[Callable] = None
        self.on_client_disconnect: Optional[Callable] = None
        self.on_message: Optional[Callable] = None
        self.on_file_header: Optional[Callable] = None
        self.on_file_chunk: Optional[Callable] = None
        self.on_file_ack: Optional[Callable] = None
        self.on_control: Optional[Callable] = None
        self.on_pong: Optional[Callable] = None

        self._running = True

    def start_server(self, host: str, port: int):
        """Start the server listener loop."""
        lsock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        lsock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            lsock.bind((host, port))
            lsock.listen(self.config.get('max_clients', 50))
            logger.info(f"Tunnel server listening on {host}:{port}")
        except Exception as e:
            logger.error(f"Failed to bind to {host}:{port}: {e}")
            return

        # Start heartbeat thread
        threading.Thread(target=self._heartbeat_loop, daemon=True).start()

        while self._running:
            try:
                conn, addr = lsock.accept()
                logger.info(f"New connection from {addr}")
                threading.Thread(
                    target=self._handle_handshake_server,
                    args=(conn, addr),
                    daemon=True
                ).start()
            except Exception as e:
                if self._running:
                    logger.error(f"Accept error: {e}")
                break

    def connect_to_server(self, host: str, port: int) -> bool:
        """Connect to the server and perform handshake. Client mode."""
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(60) # Increased from 30
        try:
            sock.connect((host, port))
            return self._handle_handshake_client(sock, (host, port))
        except Exception as e:
            logger.error(f"Connection to server {host}:{port} failed: {e}")
            return False

    def _handle_handshake_server(self, conn, addr):
        """Server-side ML-KEM handshake."""
        try:
            # 1. Send our info
            logger.debug("Server: Sending HANDSHAKE_INIT")
            init_payload = self.server_public_key + self.server_node_id.encode()
            init_pkt = AESCipher.build_unencrypted_packet(PacketType.HANDSHAKE_INIT, init_payload)
            conn.sendall(init_pkt)

            # 2. Receive client init
            logger.debug("Server: Waiting for client HANDSHAKE_INIT")
            body = recv_packet(conn)
            ptype, payload = AESCipher.parse_unencrypted_packet(body)
            if ptype != PacketType.HANDSHAKE_INIT:
                raise ValueError(f"Expected HANDSHAKE_INIT, got {ptype}")
            
            client_pub = payload[:1184]
            client_node_id = payload[1184:1184+64].decode()
            client_username = payload[1184+64:].decode() or f"Node_{client_node_id[:8]}"
            logger.info(f"Server: Received client init from {client_username} ({client_node_id[:16]}...)")
            
            # Validate client ID
            if self.kem.compute_node_id(client_pub) != client_node_id:
                raise ValueError("Client Node ID mismatch")

            # 4. Server encapsulates
            server_ct, server_ss = self.kem.encapsulate(client_pub)
            
            # 5. Generate salt
            hkdf_salt = os.urandom(32)
            
            # 6. Send HANDSHAKE_ACK
            logger.debug("Server: Sending HANDSHAKE_ACK")
            ack_payload = self.server_node_id.encode() + server_ct + hkdf_salt
            ack_pkt = AESCipher.build_unencrypted_packet(PacketType.HANDSHAKE_ACK, ack_payload)
            conn.sendall(ack_pkt)

            # 7. Receive client KEM
            logger.debug("Server: Waiting for client HANDSHAKE_KEM")
            body = recv_packet(conn)
            ptype, client_ct = AESCipher.parse_unencrypted_packet(body)
            if ptype != PacketType.HANDSHAKE_KEM:
                raise ValueError(f"Expected HANDSHAKE_KEM, got {ptype}")

            # 8. Server decapsulates
            client_ss = self.kem.decapsulate(client_ct, self.server_private_key)
            
            # 9. Derive keys
            session_secret = bytes(a ^ b for a, b in zip(server_ss, client_ss))
            aes_key, hmac_key = AESCipher.derive_keys(session_secret, hkdf_salt)
            
            # 10. Verify key consistency (Hash of the key)
            key_hash = hashlib.sha3_256(aes_key).hexdigest()
            logger.debug(f"Server: Derived AES Key Hash: {key_hash[:16]}...")

            # 11. Send HANDSHAKE_COMPLETE
            logger.debug("Server: Sending HANDSHAKE_COMPLETE")
            comp_pkt = AESCipher.build_packet(PacketType.HANDSHAKE_COMPLETE, key_hash.encode(), aes_key)
            conn.sendall(comp_pkt)

            # 12. Receive client HANDSHAKE_COMPLETE
            logger.debug("Server: Waiting for client HANDSHAKE_COMPLETE")
            body = recv_packet(conn)
            ptype, client_res = AESCipher.parse_packet(body, aes_key)
            if ptype != PacketType.HANDSHAKE_COMPLETE:
                raise ValueError(f"Expected final HANDSHAKE_COMPLETE, got {ptype}")
            
            if client_res.decode() != key_hash:
                raise ValueError("Key verification failed: Client derived a different key!")

            logger.info(f"Server: Handshake COMPLETE for {client_node_id[:16]}...")


            # Handshake success!
            client_info = {
                'node_id': client_node_id,
                'socket': conn,
                'aes_key': aes_key,
                'hmac_key': hmac_key,
                'username': f"Node_{client_node_id[:8]}", # Placeholder
                'ip_address': addr[0],
                'connection_time': time.time(),
                'bytes_sent': 0,
                'bytes_received': 0,
                'last_seen': time.time(),
                'send_lock': threading.Lock(),
            }

            with self._clients_lock:
                self._clients[client_node_id] = client_info

            if self.on_client_connect:
                self.on_client_connect(client_node_id, client_username, client_pub, addr[0])

            # Start receive loop
            self._receive_loop(client_node_id)

        except Exception as e:
            logger.error(f"Server handshake failed with {addr}: {e}")
            conn.close()

    def _handle_handshake_client(self, sock, addr):
        """Client-side ML-KEM handshake."""
        try:
            # 1. Generate client keypair
            pub_c, priv_c = self.kem.generate_keypair()
            client_node_id = self.kem.compute_node_id(pub_c)
            
            # 2. Receive server's HANDSHAKE_INIT
            logger.debug("Client: Waiting for server HANDSHAKE_INIT")
            body = recv_packet(sock)
            ptype, payload = AESCipher.parse_unencrypted_packet(body)
            if ptype != PacketType.HANDSHAKE_INIT:
                raise ValueError(f"Expected HANDSHAKE_INIT, got {ptype}")
            
            server_pub = payload[:1184]
            server_node_id = payload[1184:1184+64].decode()
            logger.info(f"Client: Received server init from {server_node_id[:16]}...")

            # 3. Client encapsulates a secret for the server
            ct_c, ss_c = self.kem.encapsulate(server_pub)
            
            # 4. Send client HANDSHAKE_INIT
            logger.debug("Client: Sending HANDSHAKE_INIT")
            init_payload = pub_c + client_node_id.encode() + self.my_username.encode()
            init_pkt = AESCipher.build_unencrypted_packet(PacketType.HANDSHAKE_INIT, init_payload)
            sock.sendall(init_pkt)

            # 5. Receive HANDSHAKE_ACK from server
            logger.debug("Client: Waiting for HANDSHAKE_ACK")
            body = recv_packet(sock)
            ptype, payload = AESCipher.parse_unencrypted_packet(body)
            if ptype != PacketType.HANDSHAKE_ACK:
                raise ValueError(f"Expected HANDSHAKE_ACK, got {ptype}")
            
            # server_node_id_received = payload[:64]
            ct_s = payload[64:64+1088]
            hkdf_salt = payload[64+1088:64+1088+32]

            # 6. Send HANDSHAKE_KEM (our ciphertext for the server)
            logger.debug("Client: Sending HANDSHAKE_KEM")
            kem_pkt = AESCipher.build_unencrypted_packet(PacketType.HANDSHAKE_KEM, ct_c)
            sock.sendall(kem_pkt)

            # 7. Recover server's secret from ct_s
            ss_s = self.kem.decapsulate(ct_s, priv_c)
            
            # 8. Derive session keys
            session_secret = bytes(a ^ b for a, b in zip(ss_s, ss_c))
            aes_key, hmac_key = AESCipher.derive_keys(session_secret, hkdf_salt)
            
            # 9. Verify key consistency
            key_hash = hashlib.sha3_256(aes_key).hexdigest()
            logger.debug(f"Client: Derived AES Key Hash: {key_hash[:16]}...")

            # 10. Receive server's final HANDSHAKE_COMPLETE
            logger.debug("Client: Waiting for server HANDSHAKE_COMPLETE")
            body = recv_packet(sock)
            ptype, server_res = AESCipher.parse_packet(body, aes_key)
            if ptype != PacketType.HANDSHAKE_COMPLETE:
                raise ValueError(f"Expected final HANDSHAKE_COMPLETE, got {ptype}")
            
            if server_res.decode() != key_hash:
                raise ValueError("Key verification failed: Server derived a different key!")

            # Handshake success! Populate client_info
            client_info = {
                'node_id': server_node_id,
                'socket': sock,
                'aes_key': aes_key,
                'hmac_key': hmac_key,
                'username': 'Server',
                'ip_address': addr[0],
                'connection_time': time.time(),
                'bytes_sent': 0,
                'bytes_received': 0,
                'last_seen': time.time(),
                'send_lock': threading.Lock(),
            }

            with self._clients_lock:
                self._clients[server_node_id] = client_info
            
            self.server_node_id = server_node_id

            # 11. Start receive loop AFTER adding to _clients but BEFORE sending final HANDSHAKE_COMPLETE
            threading.Thread(target=self._receive_loop, args=(server_node_id,), daemon=True).start()

            # 12. Send back our HANDSHAKE_COMPLETE
            logger.debug("Client: Sending final HANDSHAKE_COMPLETE")
            comp_pkt = AESCipher.build_packet(PacketType.HANDSHAKE_COMPLETE, key_hash.encode(), aes_key)
            sock.sendall(comp_pkt)

            logger.info("Client: Handshake COMPLETE")
            self.my_node_id = client_node_id

            return True

        except Exception as e:
            logger.error(f"Client handshake failed with server: {e}")
            sock.close()
            return False

    def _receive_loop(self, node_id: str):
        """Packet receive loop for a given connection."""
        with self._clients_lock:
            client = self._clients.get(node_id)
        if not client:
            return

        sock = client['socket']
        aes_key = client['aes_key']

        while self._running:
            try:
                body = recv_packet(sock)
                if not body:
                    break
                
                client['bytes_received'] += len(body) + 4
                self.stats.record_bytes('recv', len(body) + 4)
                client['last_seen'] = time.time()

                pkt_type, payload = AESCipher.parse_packet(body, aes_key)
                logger.debug(f"Received packet type {pkt_type} from {node_id[:8]}")

                if pkt_type == PacketType.PING:
                    self.send(node_id, PacketType.PONG, b'')
                elif pkt_type == PacketType.PONG:
                    if self.on_pong:
                        self.on_pong(node_id, payload)
                elif pkt_type == PacketType.MESSAGE:
                    if self.on_message:
                        self.on_message(node_id, payload)
                elif pkt_type == PacketType.FILE_HEADER:
                    if self.on_file_header:
                        self.on_file_header(node_id, payload)
                elif pkt_type == PacketType.FILE_CHUNK:
                    if self.on_file_chunk:
                        self.on_file_chunk(node_id, payload)
                elif pkt_type == PacketType.FILE_ACK:
                    if self.on_file_ack:
                        self.on_file_ack(node_id, payload)
                elif pkt_type == PacketType.CONTROL:
                    if self.on_control:
                        self.on_control(node_id, payload)
                elif pkt_type == PacketType.CLIENT_LIST:
                    if hasattr(self, 'on_client_list') and self.on_client_list:
                        self.on_client_list(node_id, payload)
                elif pkt_type == PacketType.BLOCKCHAIN_SYNC:
                    if hasattr(self, 'on_blockchain_sync') and self.on_blockchain_sync:
                        self.on_blockchain_sync(node_id, payload)
                
            except (ConnectionError, OSError, EOFError, AuthenticationError) as e:
                logger.warning(f"Connection to {node_id[:8]} lost: {e}")
                break
            except Exception as e:
                logger.error(f"Error in receive loop for {node_id[:8]}: {e}")
                break
        
        self._handle_disconnect(node_id)

    def _handle_disconnect(self, node_id: str):
        with self._clients_lock:
            client = self._clients.pop(node_id, None)
        
        if client:
            try:
                client['socket'].close()
            except:
                pass
            if self.on_client_disconnect:
                self.on_client_disconnect(node_id)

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
                self.stats.record_bytes('send', len(packet))
                return True
            except OSError as e:
                logger.error(f"Send to {destination_node_id[:8]} failed: {e}")
                return False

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

    def _heartbeat_loop(self):
        interval = self.config.get('heartbeat_interval_seconds', 30)
        timeout = self.config.get('heartbeat_timeout_seconds', 10)
        
        while self._running:
            time.sleep(interval)
            now = time.time()
            with self._clients_lock:
                clients_to_check = list(self._clients.items())
            
            for nid, client in clients_to_check:
                if now - client['last_seen'] > interval + timeout:
                    logger.warning(f"Heartbeat timeout for {nid[:8]}")
                    # Disconnect handled in receive loop or here
                    # To be safe, we close socket here
                    try:
                        client['socket'].close()
                    except:
                        pass
                else:
                    self.send(nid, PacketType.PING, b'')

    def get_session_key(self, node_id: str) -> Optional[bytes]:
        with self._clients_lock:
            client = self._clients.get(node_id)
            return client['aes_key'] if client else None

    def stop(self):
        self._running = False
        with self._clients_lock:
            for client in self._clients.values():
                try:
                    client['socket'].close()
                except:
                    pass
            self._clients.clear()
