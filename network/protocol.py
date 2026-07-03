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
