"""Run API tests with proper JWT key setup."""

import os
import subprocess
import sys

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.backends import default_backend


def ensure_jwt_keys():
    if not os.environ.get("JWT_PRIVATE_KEY") or not os.environ.get("JWT_PUBLIC_KEY"):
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


if __name__ == "__main__":
    ensure_jwt_keys()
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/api/test_api.py", "-q"],
        env=os.environ.copy(),
    )
    sys.exit(result.returncode)
