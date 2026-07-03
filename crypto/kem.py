"""
crypto/kem.py — ML-KEM-768 Post-Quantum Key Encapsulation
Implements key generation, encapsulation, and decapsulation using the
NIST-standardized ML-KEM-768 algorithm via the Open Quantum Safe library.
"""
import hashlib
import os
import logging

logger = logging.getLogger(__name__)

# --- liboqs Initialization ---
# Required for Python 3.8+ on Windows to find the DLL
if os.name == 'nt':
    # This finds the 'bin' folder relative to the current file
    _bin_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'bin')
    if os.path.exists(_bin_dir):
        # 1. Adds the 'bin' folder to the DLL search path
        os.add_dll_directory(_bin_dir)
        # 2. Informs the oqs package where the root directory is
        os.environ["OQS_INSTALL_PATH"] = os.path.dirname(os.path.dirname(__file__))
# -----------------------------

# Detect correct algorithm name at import time
_KEM_ALGO = None

def _get_kem_algo() -> str:
    global _KEM_ALGO
    if _KEM_ALGO is not None:
        return _KEM_ALGO
    try:
        import oqs
        # Try ML-KEM-768 first, then fall back to Kyber768
        enabled = oqs.get_enabled_kem_mechanisms()
        for name in ['ML-KEM-768', 'Kyber768']:
            if name in enabled:
                _KEM_ALGO = name
                logger.info(f"Using KEM algorithm: {name}")
                return name
        raise RuntimeError(
            f"Neither ML-KEM-768 nor Kyber768 found in enabled mechanisms. "
            f"Available: {enabled}"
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
