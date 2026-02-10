"""Task 05 - CryptoManager class.

Encrypts and decrypts text using Fernet symmetric encryption with a password-derived key.
"""

import base64
import hashlib

from cryptography.fernet import Fernet


class CryptoManager:
    """Encrypts and decrypts text using Fernet with a password-derived key."""

    def __init__(self, algorithm: str = "fernet", password: str = ""):
        if algorithm != "fernet":
            raise ValueError(f"Unsupported algorithm '{algorithm}'. Only 'fernet' is supported.")
        if not password:
            raise ValueError("Password must not be empty.")
        self.algorithm = algorithm
        self._fernet = self._make_fernet(password)

    @staticmethod
    def _make_fernet(password: str) -> Fernet:
        """Derive a Fernet key from a password using SHA-256."""
        key = hashlib.sha256(password.encode()).digest()
        fernet_key = base64.urlsafe_b64encode(key)
        return Fernet(fernet_key)

    def encrypt(self, text: str) -> str:
        """Encrypt plaintext and return a base64-encoded token string."""
        return self._fernet.encrypt(text.encode()).decode()

    def decrypt(self, token: str) -> str:
        """Decrypt a Fernet token string and return plaintext."""
        return self._fernet.decrypt(token.encode()).decode()


def demo(text: str, password: str, action: str = "encrypt") -> dict:
    """Encrypt or decrypt text with the given password."""
    cm = CryptoManager(algorithm="fernet", password=password)
    if action == "encrypt":
        encrypted = cm.encrypt(text)
        return {"action": "encrypt", "input": text, "result": encrypted}
    elif action == "decrypt":
        decrypted = cm.decrypt(text)
        return {"action": "decrypt", "input": text, "result": decrypted}
    else:
        raise ValueError(f"Unknown action '{action}'. Use 'encrypt' or 'decrypt'.")


if __name__ == "__main__":
    import json
    import sys

    if len(sys.argv) < 3:
        print("Usage: python task_05.py <text> <password> [encrypt|decrypt]")
        sys.exit(1)
    t = sys.argv[1]
    p = sys.argv[2]
    a = sys.argv[3] if len(sys.argv) > 3 else "encrypt"
    print(json.dumps(demo(t, p, a), indent=2))
