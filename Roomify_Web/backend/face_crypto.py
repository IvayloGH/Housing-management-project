import os
import math
import struct

from dotenv import load_dotenv
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

load_dotenv()

PREFIX = b"RF1"
AAD = b"roomify:face-template:v1"


def _get_key() -> bytes:
    value = os.getenv("FACE_TEMPLATE_KEY")

    if not value:
        raise RuntimeError("FACE_TEMPLATE_KEY is not configured")

    try:
        key = bytes.fromhex(value)
    except ValueError as exc:
        raise RuntimeError(
            "FACE_TEMPLATE_KEY must be 64 hexadecimal characters"
        ) from exc

    if len(key) != 32:
        raise RuntimeError(
            "FACE_TEMPLATE_KEY must be 64 hexadecimal characters"
        )

    return key


def encrypt_template(template: list[float]) -> bytes:
    if len(template) != 512 or not all(
        math.isfinite(x) for x in template
    ):
        raise ValueError("Expected 512 finite embedding values")

    payload = struct.pack("!512f", *template)

    nonce = os.urandom(12)

    ciphertext = AESGCM(_get_key()).encrypt(
        nonce, payload, AAD
    )

    return PREFIX + nonce + ciphertext


def decrypt_template(data: bytes) -> list[float]:
    data = bytes(data)

    if (
        not data.startswith(PREFIX)
        or len(data) < len(PREFIX) + 12 + 16
    ):
        raise ValueError("Invalid encrypted face-template format")

    nonce = data[len(PREFIX):len(PREFIX) + 12]
    ciphertext = data[len(PREFIX) + 12:]

    payload = AESGCM(_get_key()).decrypt(
        nonce, ciphertext, AAD
    )

    if len(payload) != 512 * 4:
        raise ValueError("Invalid decrypted template length")

    template = list(struct.unpack("!512f", payload))

    if not all(math.isfinite(x) for x in template):
        raise ValueError("Invalid embedding values")

    return template