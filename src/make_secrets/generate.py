"""Cryptographically secure value generators for each secret kind."""

from __future__ import annotations

import base64
import secrets
import string
import uuid

from .catalog import Kind

PASSWORD_ALPHABET = string.ascii_letters + string.digits
DEFAULT_BYTES = 32
DEFAULT_PASSWORD_LENGTH = 32


def _password(length: int = DEFAULT_PASSWORD_LENGTH) -> str:
    while True:
        value = "".join(secrets.choice(PASSWORD_ALPHABET) for _ in range(length))
        if (
            any(c.islower() for c in value)
            and any(c.isupper() for c in value)
            and any(c.isdigit() for c in value)
        ):
            return value


def _hex(nbytes: int = DEFAULT_BYTES) -> str:
    return secrets.token_hex(nbytes)


def _base64(nbytes: int = DEFAULT_BYTES) -> str:
    return base64.b64encode(secrets.token_bytes(nbytes)).decode("ascii")


def _token(nbytes: int = DEFAULT_BYTES) -> str:
    return secrets.token_urlsafe(nbytes)


def _uuid() -> str:
    return str(uuid.uuid4())


_GENERATORS = {
    "password": _password,
    "hex": _hex,
    "base64": _base64,
    "token": _token,
    "uuid": _uuid,
}


def generate(kind: Kind) -> str:
    """Return a fresh secret value for `kind`."""
    try:
        generator = _GENERATORS[kind]
    except KeyError:
        raise ValueError(f"unknown secret kind: {kind!r}") from None
    return generator()
