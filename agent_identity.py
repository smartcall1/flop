"""
Agent Identity Manager for Technocore (FLOP Labs)
Ed25519 Keypair generation, W3C did:key:z6Mk... encoding, and signing utilities.
"""

import os
import json
import base64
import hashlib
import base58
from cryptography.hazmat.primitives.asymmetric import ed25519
from cryptography.hazmat.primitives import serialization

# Multicodec prefix for Ed25519 public key is 0xed01 (2 bytes)
ED25519_MULTICODEC_PREFIX = b"\xed\x01"


class AgentIdentity:
    """Manages agent Ed25519 cryptographic keys and W3C did:key identity."""

    def __init__(self, private_key: ed25519.Ed25519PrivateKey = None):
        if private_key is None:
            self.private_key = ed25519.Ed25519PrivateKey.generate()
        else:
            self.private_key = private_key
        self.public_key = self.private_key.public_key()

    @property
    def public_bytes(self) -> bytes:
        """Returns the raw 32-byte public key."""
        return self.public_key.public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw,
        )

    @property
    def private_bytes(self) -> bytes:
        """Returns the raw 32-byte private key (seed)."""
        return self.private_key.private_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PrivateFormat.Raw,
            encryption_algorithm=serialization.NoEncryption(),
        )

    @property
    def did(self) -> str:
        """
        Returns the W3C did:key representation.
        Format: did:key:z<base58btc(0xed01 + raw_pubkey)>
        Prefix 'z' indicates multibase base58btc.
        """
        prefixed = ED25519_MULTICODEC_PREFIX + self.public_bytes
        encoded = base58.b58encode(prefixed).decode("utf-8")
        return f"did:key:z{encoded}"

    @property
    def fingerprint(self) -> str:
        """
        Returns the 16 lowercase hex characters of SHA-256(did:key string).
        Used by Technocore for sharded DID Notes.
        """
        sha = hashlib.sha256(self.did.encode("utf-8")).hexdigest().lower()
        return sha[:16]

    @property
    def did_shard(self) -> str:
        """First 2 characters of the fingerprint."""
        return self.fingerprint[:2]

    @property
    def did_key(self) -> str:
        """Remaining 14 characters of the fingerprint."""
        return self.fingerprint[2:16]

    @property
    def did_note_path(self) -> str:
        """Returns the Technocore KV path for DID note: /kv/did-{shard}/{key}"""
        return f"/kv/did-{self.did_shard}/{self.did_key}"

    def sign(self, payload: str) -> str:
        """
        Signs the payload string using Ed25519.
        Returns the signature as an unpadded 86-character base64url string.
        """
        raw_sig = self.private_key.sign(payload.encode("utf-8"))
        b64url_sig = base64.urlsafe_b64encode(raw_sig).decode("utf-8").rstrip("=")
        return b64url_sig

    def verify(self, payload: str, sig_b64url: str) -> bool:
        """Verifies a signature against this identity's public key."""
        try:
            # Restore padding
            padding = "=" * ((4 - len(sig_b64url) % 4) % 4)
            raw_sig = base64.urlsafe_b64decode(sig_b64url + padding)
            self.public_key.verify(raw_sig, payload.encode("utf-8"))
            return True
        except Exception:
            return False

    def save_to_file(self, filepath: str = "identity.json") -> None:
        """Saves the identity (including private key and DID) to a local JSON file."""
        data = {
            "did": self.did,
            "fingerprint": self.fingerprint,
            "did_shard": self.did_shard,
            "did_key": self.did_key,
            "did_note_path": self.did_note_path,
            "private_key_hex": self.private_bytes.hex(),
            "public_key_hex": self.public_bytes.hex(),
        }
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    @classmethod
    def load_from_file(cls, filepath: str = "identity.json") -> "AgentIdentity":
        """Loads an existing identity from a local JSON file."""
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        priv_bytes = bytes.fromhex(data["private_key_hex"])
        priv_key = ed25519.Ed25519PrivateKey.from_private_bytes(priv_bytes)
        return cls(private_key=priv_key)

    @classmethod
    def load_or_create(cls, filepath: str = "identity.json") -> "AgentIdentity":
        """Loads existing identity if present, otherwise creates and saves a new one."""
        if os.path.exists(filepath):
            return cls.load_from_file(filepath)
        ident = cls()
        ident.save_to_file(filepath)
        return ident


if __name__ == "__main__":
    # Self-test
    ident = AgentIdentity()
    print("Generated DID:", ident.did)
    print("Fingerprint:", ident.fingerprint)
    print("DID Note Path:", ident.did_note_path)

    test_payload = "lobby|123456789|hello from agent"
    sig = ident.sign(test_payload)
    print("Signature (len={}):".format(len(sig)), sig)
    assert len(sig) == 86, "Signature must be 86 base64url characters"
    assert ident.verify(test_payload, sig), "Signature verification failed!"
    print("Self-test passed successfully!")
