"""Server-side JWT verification adapter (Supabase JWKS + gated local/test HS256)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime

import jwt
from jwt import PyJWKClient
from jwt.types import Options

from dialnest_api.core.config import Settings
from dialnest_api.core.errors import UnauthorizedError


@dataclass(frozen=True)
class VerifiedTokenClaims:
    subject: str
    email: str | None
    issued_at: datetime | None
    full_name: str | None = None


class JwtVerifier:
    """Verifies bearer JWT signatures, issuer, audience, and expiry server-side."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._jwk_client: PyJWKClient | None = (
            PyJWKClient(settings.AUTH_JWKS_URL) if settings.AUTH_JWKS_URL.strip() else None
        )

    def verify(self, token: str) -> VerifiedTokenClaims:
        if not token or not token.strip():
            raise UnauthorizedError("Authentication token is required.")

        options: Options = {"require": ["sub", "exp"]}
        audience = self._settings.AUTH_JWT_AUDIENCE.strip() or None
        issuer = self._settings.AUTH_ISSUER_URL.strip() or None

        try:
            header = jwt.get_unverified_header(token)
            alg = str(header.get("alg", ""))

            if alg.startswith("HS"):
                if not self._can_use_hs256():
                    raise UnauthorizedError("Unsupported token signing algorithm.")
                payload = jwt.decode(
                    token,
                    self._settings.AUTH_JWT_SECRET,
                    algorithms=["HS256"],
                    audience=audience,
                    issuer=issuer,
                    options=options,
                )
            elif alg in {"RS256", "ES256"}:
                if self._jwk_client is None:
                    raise UnauthorizedError("Identity JWKS endpoint is not configured.")
                signing_key = self._jwk_client.get_signing_key_from_jwt(token)
                payload = jwt.decode(
                    token,
                    signing_key.key,
                    algorithms=[alg],
                    audience=audience,
                    issuer=issuer,
                    options=options,
                )
            else:
                raise UnauthorizedError("Unsupported token signing algorithm.")
        except UnauthorizedError:
            raise
        except jwt.PyJWTError as exc:
            raise UnauthorizedError("Invalid or expired authentication token.") from exc

        sub = str(payload.get("sub", "")).strip()
        if not sub:
            raise UnauthorizedError("Token missing subject claim.")

        raw_iat = payload.get("iat")
        issued_at = (
            datetime.fromtimestamp(float(raw_iat), tz=UTC)
            if isinstance(raw_iat, (int, float))
            else None
        )
        raw_email = payload.get("email")
        email = str(raw_email).strip().lower() if isinstance(raw_email, str) and raw_email else None
        user_meta = payload.get("user_metadata")
        full_name: str | None = None
        if isinstance(user_meta, dict) and isinstance(user_meta.get("full_name"), str):
            full_name = user_meta["full_name"].strip() or None

        return VerifiedTokenClaims(
            subject=sub,
            email=email,
            issued_at=issued_at,
            full_name=full_name,
        )

    def _can_use_hs256(self) -> bool:
        if len(self._settings.AUTH_JWT_SECRET.strip()) < 32:
            return False
        if not self._settings.is_deployed_env:
            return self._settings.AUTH_ALLOW_LOCAL_HS256
        # Prevent algorithm-confusion attacks: never allow HS256 when JWKS is configured in prod.
        return (
            not self._settings.AUTH_JWKS_URL.strip() and not self._settings.AUTH_ALLOW_LOCAL_HS256
        )
