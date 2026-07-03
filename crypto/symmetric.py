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
