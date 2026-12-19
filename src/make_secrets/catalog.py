"""The secrets `make-secrets` knows how to generate.

Add an entry here to make a new secret available in the picker.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

Kind = Literal["password", "token", "hex", "base64", "uuid"]


@dataclass(frozen=True)
class SecretSpec:
    key: str  # file name stem: <key>.txt
    subject: str  # human-readable name
    kind: Kind  # generator / encoding used for the value
    hint: str  # one-liner shown in the picker


CATALOG: tuple[SecretSpec, ...] = (
    SecretSpec(
        key="db_password",
        subject="Database password",
        kind="password",
        hint="Postgres / MySQL user password",
    ),
    SecretSpec(
        key="jwt_secret",
        subject="JWT signing secret",
        kind="hex",
        hint="HS256 signing key (64 hex chars)",
    ),
    SecretSpec(
        key="session_secret",
        subject="Session secret",
        kind="base64",
        hint="Cookie signing key (32 random bytes, base64)",
    ),
    SecretSpec(
        key="encryption_key",
        subject="Encryption key",
        kind="base64",
        hint="AES-256 key (32 random bytes, base64)",
    ),
    SecretSpec(
        key="api_key",
        subject="API key",
        kind="token",
        hint="URL-safe bearer token",
    ),
    SecretSpec(
        key="webhook_secret",
        subject="Webhook signing secret",
        kind="hex",
        hint="HMAC verification key (64 hex chars)",
    ),
    SecretSpec(
        key="smtp_password",
        subject="SMTP password",
        kind="password",
        hint="Outbound mail password",
    ),
    SecretSpec(
        key="oauth_client_secret",
        subject="OAuth client secret",
        kind="token",
        hint="OAuth provider client secret",
    ),
)
