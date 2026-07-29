"""Test configuration for LeadForge AI."""

import os
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.backends import default_backend


def _ensure_jwt_keys() -> None:
    """Generate JWT keys for tests if env vars are not set."""
    private_key_pem = os.environ.get("JWT_PRIVATE_KEY")
    public_key_pem = os.environ.get("JWT_PUBLIC_KEY")

    if private_key_pem and public_key_pem:
        return

    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
        backend=default_backend(),
    )
    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )
    public_pem = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )

    os.environ["JWT_PRIVATE_KEY"] = private_pem.decode()
    os.environ["JWT_PUBLIC_KEY"] = public_pem.decode()


_ensure_jwt_keys()
