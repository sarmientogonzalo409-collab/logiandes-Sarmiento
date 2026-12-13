import logging
import os

import jwt

from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from jwt import PyJWKClient
from jwt.exceptions import (
    InvalidTokenError,
    PyJWKClientError,
    PyJWKClientConnectionError,
    ExpiredSignatureError
)

logger = logging.getLogger("uvicorn.error")

ISSUER = os.getenv(
    "JWT_ISSUER",
    "https://api.logiandes.local:8443/realms/logiandes"
)

AUDIENCE = os.getenv(
    "JWT_AUDIENCE",
    "logiandes-api"
)

JWKS_URL = os.getenv(
    "JWT_JWKS_URL",
    "http://keycloak.logiandes.svc.cluster.local:8080"
    "/realms/logiandes/protocol/openid-connect/certs"
)

jwks_client = PyJWKClient(
    JWKS_URL,
    cache_jwk_set=True,
    lifespan=300,
    timeout=5
)

bearer = HTTPBearer(auto_error=False)


def unauthorized(reason):
    logger.warning(
        "AUTHN_DENIED reason=%s",
        reason
    )

    return HTTPException(
        status_code=401,
        detail="Token ausente, invalido o expirado",
        headers={"WWW-Authenticate": "Bearer"}
    )


def authenticate(
    credentials: HTTPAuthorizationCredentials = Depends(bearer)
):
    if credentials is None:
        raise unauthorized("missing_token")

    token = credentials.credentials

    try:
        header = jwt.get_unverified_header(token)

        if header.get("alg") != "RS256":
            raise unauthorized("invalid_algorithm")

        signing_key = jwks_client.get_signing_key_from_jwt(
            token
        )

        claims = jwt.decode(
            token,
            signing_key.key,
            algorithms=["RS256"],
            issuer=ISSUER,
            audience=AUDIENCE,
            options={
                "require": [
                    "exp",
                    "iss",
                    "aud",
                    "sub"
                ]
            }
        )

        if claims.get("typ") != "Bearer":
            raise unauthorized("invalid_token_type")

    except ExpiredSignatureError:
        raise unauthorized("expired_token")

    except PyJWKClientConnectionError:
        logger.error("AUTHN_ERROR reason=jwks_unavailable")

        raise HTTPException(
            status_code=503,
            detail="Servicio de autenticacion no disponible"
        )

    except (InvalidTokenError, PyJWKClientError):
        raise unauthorized("invalid_token")

    return claims


def require_roles(*allowed_roles):

    def authorize(claims=Depends(authenticate)):

        roles = claims.get(
            "realm_access", {}
        ).get("roles", [])

        if not set(roles).intersection(allowed_roles):

            logger.warning(
                "AUTHZ_DENIED reason=insufficient_role sub=%s",
                claims.get("sub")
            )

            raise HTTPException(
                status_code=403,
                detail="Permisos insuficientes"
            )

        logger.info(
            "AUTHZ_ALLOWED sub=%s",
            claims.get("sub")
        )

        return claims

    return authorize
