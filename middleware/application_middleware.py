"""
Auto-generated middleware file
Contains middleware functions and groups defined in the collection
"""

import os
from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from typing import Callable, List, Dict, Any
import jwt
from clerk_backend_api import Clerk
from clerk_backend_api.security.types import AuthenticateRequestOptions
import httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from textwrap import dedent


# Middleware: CORS Middleware
# Slug: cors_middleware
async def cors_middleware(request: Request) -> Dict[str, Any]:
    """
    CORS Middleware
    Generated from middleware ID: mid_c2fca2286cfd4ed1881166dd083c2e8b
    """
    try:

        def setup_cors_middleware(app: FastAPI):
            """
            Setup CORS middleware with configuration from environment variables
            """

            # Get CORS configuration from environment variables
            origins = os.getenv("CORS_ORIGIN", "*").split(",")
            methods = os.getenv("CORS_METHOD", "GET,POST,PUT,DELETE,OPTIONS").split(",")
            allowed_headers = os.getenv("CORS_HEADERS", "*").split(",")
            exposed_headers = (
                os.getenv("CORS_EXPOSED_HEADERS", "").split(",")
                if os.getenv("CORS_EXPOSED_HEADERS")
                else []
            )
            credentials = os.getenv("CORS_CREDENTIALS", "false").lower() == "true"
            max_age = int(os.getenv("CORS_MAX_AGE", "3600"))

            # Add CORS middleware
            app.add_middleware(
                CORSMiddleware,
                allow_origins=origins,
                allow_credentials=credentials,
                allow_methods=methods,
                allow_headers=allowed_headers,
                expose_headers=exposed_headers,
                max_age=max_age,
            )

            return app

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Middleware error: {str(e)}")


# Middleware: Google Calendar Integration Integration Middleware
# Slug: calendar_integration_middleware
async def calendar_integration_middleware(request: Request) -> Dict[str, Any]:
    """
    Google Calendar Integration Integration Middleware
    Generated from middleware ID: mid_f06bdecbb25047e79cea5d4f5791e204
    """
    try:
        import os
        import json
        import httpx
        from datetime import datetime, timezone, timedelta
        from fastapi import HTTPException
        from sqlalchemy.exc import SQLAlchemyError
        from sqlalchemy import text
        from database import SessionLocal
        from loguru import logger

        def _mask(t):
            """Mask a secret-like value for safe logging."""
            if t is None:
                return "<missing>"
            if not isinstance(t, str):
                return f"<non-str:{type(t).__name__}>"
            if not t:
                return "<empty>"
            if len(t) <= 8:
                return "<short>"
            return f"{t[:4]}...{t[-4:]}"

        def _summarize_request(request: Request) -> dict:
            """Return a small dict of non-secret request info suitable for DEBUG logs."""
            authz = request.headers.get("authorization") or request.headers.get(
                "Authorization"
            )
            cookies = list(request.cookies.keys()) if request.cookies else []
            try:
                query_params = dict(request.query_params)
            except Exception:
                query_params = {}
            return {
                "method": request.method,
                "path": request.url.path,
                "client": request.client.host if request.client else None,
                "has_authz": bool(authz),
                "authz_len": len(authz) if authz else 0,
                "cookie_keys": cookies,
                "query_params": query_params,
                "user_agent": request.headers.get("user-agent")
                or request.headers.get("User-Agent"),
            }

        def _log_request_state(prefix: str, request: Request) -> None:
            """Dump the relevant slices of request.state so we can see whether the
            integration/token plumbing actually populated them."""
            integration = getattr(request.state, "integration", None)
            calendar = getattr(integration, "calendar", None) if integration else None
            sheets = getattr(integration, "sheets", None) if integration else None
            token_via_calendar = getattr(calendar, "token", None) if calendar else None
            token_via_sheets = getattr(sheets, "token", None) if sheets else None
            legacy_token = getattr(request.state, "integration_token", None)
            legacy_provider = getattr(request.state, "integration_provider", None)
            logger.debug(
                "{} request.state | integration_present={} calendar_present={} sheets_present={} "
                "token_via_calendar_present={} token_via_sheets_present={} "
                "legacy_token_present={} legacy_provider={} masked_cal={} masked_sheets={} masked_legacy={}",
                prefix,
                integration is not None,
                calendar is not None,
                sheets is not None,
                bool(token_via_calendar),
                bool(token_via_sheets),
                bool(legacy_token),
                legacy_provider,
                _mask(token_via_calendar),
                _mask(token_via_sheets),
                _mask(legacy_token),
            )

        #  Configuration (env-driven, no user input)
        PROVIDER = "calendar"
        PROVIDER_TOKEN_URL = "https://oauth2.googleapis.com/token"
        INTEGRATION_TABLE = "mayson_integrations"
        GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
        GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")
        EXPIRY_SAFETY_WINDOW_SECONDS = 60  # refresh 60s before actual expiry

        logger.debug(
            "[calendar-int.mw] calendar_integration_middleware config | PROVIDER={!r} TABLE={!r} "
            "GOOGLE_CLIENT_ID_present={} GOOGLE_CLIENT_SECRET_present={} safety_window_s={}",
            PROVIDER,
            INTEGRATION_TABLE,
            bool(GOOGLE_CLIENT_ID),
            bool(GOOGLE_CLIENT_SECRET),
            EXPIRY_SAFETY_WINDOW_SECONDS,
        )

        missing_env = [
            name
            for name, value in (
                ("GOOGLE_CLIENT_ID", GOOGLE_CLIENT_ID),
                ("GOOGLE_CLIENT_SECRET", GOOGLE_CLIENT_SECRET),
            )
            if not value
        ]
        if missing_env:
            logger.warning(
                "[calendar-int.mw] config.missing_env | vars={}",
                missing_env,
            )
            raise HTTPException(
                status_code=500,
                detail="Google OAuth client credentials are not configured",
            )

        # Read the active connection
        access_token = None
        db = SessionLocal()
        try:
            query = text(
                f"SELECT id, access_token, refresh_token, expires_in, expires_at "
                f"FROM {INTEGRATION_TABLE} "
                f"WHERE provider = :provider AND is_active = true "
                f"ORDER BY updated_at DESC LIMIT 1"
            )
            row = db.execute(query, {"provider": PROVIDER}).fetchone()

            logger.debug(
                "[calendar-int.mw] db.lookup | provider={!r} row_found={} "
                "conn_id={} access_token_present={} refresh_token_present={} expires_in={} expires_at={}",
                PROVIDER,
                row is not None,
                row[0] if row else None,
                bool(row[1]) if row else False,
                bool(row[2]) if row else False,
                row[3] if row else None,
                row[4] if row else None,
            )

            if not row:
                raise HTTPException(
                    status_code=401,
                    detail=f"No active {PROVIDER} integration found. Please connect.",
                )

            conn_id, access_token, refresh_token, expires_in, expires_at = row

            # Check expiry
            now = datetime.now(timezone.utc)
            expires_at_dt = (
                datetime.fromisoformat(expires_at)
                if isinstance(expires_at, str)
                else expires_at
            )
            if expires_at_dt.tzinfo is None:
                expires_at_dt = expires_at_dt.replace(tzinfo=timezone.utc)

            needs_refresh = (
                now + timedelta(seconds=EXPIRY_SAFETY_WINDOW_SECONDS)
            ) >= expires_at_dt

            logger.debug(
                "[calendar-int.mw] expiry.check | now={} expires_at={} needs_refresh={} "
                "access_token_present={} masked={}",
                now.isoformat(),
                expires_at_dt.isoformat(),
                needs_refresh,
                bool(access_token),
                _mask(access_token),
            )

            if needs_refresh:
                if not refresh_token:
                    raise HTTPException(
                        status_code=401,
                        detail=f"{PROVIDER} access token expired and no refresh_token available. Please reconnect.",
                    )

                # Refresh directly with provider
                logger.info(f"Refreshing {PROVIDER} access token (id={conn_id})")
                try:
                    refresh_response = httpx.post(
                        PROVIDER_TOKEN_URL,
                        data={
                            "grant_type": "refresh_token",
                            "refresh_token": refresh_token,
                            "client_id": GOOGLE_CLIENT_ID,
                            "client_secret": GOOGLE_CLIENT_SECRET,
                        },
                        headers={
                            "Accept": "application/json",
                            "Content-Type": "application/x-www-form-urlencoded",
                        },
                        timeout=15.0,
                    )
                    refresh_response.raise_for_status()
                except httpx.HTTPError as exc:
                    logger.error(f"Failed to refresh {PROVIDER} token: {exc}")
                    raise HTTPException(
                        status_code=502,
                        detail=f"Failed to refresh {PROVIDER} token: {str(exc)}",
                    )

                new_tokens = refresh_response.json()
                new_access_token = new_tokens["access_token"]
                new_refresh_token = new_tokens.get(
                    "refresh_token", refresh_token
                )  # Google may or may not rotate
                new_token_type = new_tokens.get("token_type", "Bearer")
                new_expires_in = new_tokens.get("expires_in", expires_in or 3600)
                new_expires_at = now + timedelta(seconds=new_expires_in)
                new_scope = new_tokens.get("scope")

                # Persist the new token atomically; rollback on any DB failure so we
                # never leave the table in a half-updated state and then fall back to
                # the stale token silently.
                try:
                    # Deactivate old row
                    db.execute(
                        text(
                            f"UPDATE {INTEGRATION_TABLE} "
                            f"SET is_active = false, updated_at = CURRENT_TIMESTAMP "
                            f"WHERE id = :id"
                        ),
                        {"id": conn_id},
                    )

                    # Insert new active row
                    db.execute(
                        text(
                            f"INSERT INTO {INTEGRATION_TABLE} "
                            f"(provider, access_token, token_type, refresh_token, "
                            f" expires_in, expires_at, scope, token_metadata, is_active, "
                            f" connected_at, updated_at) "
                            f"VALUES (:provider, :access_token, :token_type, :refresh_token, "
                            f"        :expires_in, :expires_at, :scope, :token_metadata, true, "
                            f"        CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)"
                        ),
                        {
                            "provider": PROVIDER,
                            "access_token": new_access_token,
                            "token_type": new_token_type,
                            "refresh_token": new_refresh_token,
                            "expires_in": new_expires_in,
                            "expires_at": new_expires_at.replace(
                                tzinfo=None
                            ).isoformat(),  # SQLite/libsql binds only NULL/INT/REAL/TEXT/BLOB; pass datetime as ISO string
                            "scope": (
                                json.dumps(new_scope) if new_scope is not None else None
                            ),
                            "token_metadata": None,  # refresh response doesn't include it; preserved on the deactivated row
                        },
                    )
                    db.commit()

                except SQLAlchemyError as exc:
                    db.rollback()
                    logger.exception(f"Failed to persist refreshed {PROVIDER} token")
                    raise HTTPException(
                        status_code=502,
                        detail=f"Failed to persist refreshed {PROVIDER} token: {str(exc)}",
                    )

                access_token = new_access_token

                logger.debug(
                    "[calendar-int.mw] refresh.success | provider={!r} conn_id={} "
                    "new_token_present={} masked={}",
                    PROVIDER,
                    conn_id,
                    bool(access_token),
                    _mask(access_token),
                )

        finally:
            db.close()

        # Guard: if we still have no usable token for any reason, surface a clear 401
        # rather than letting the request proceed with `None` / a stale value.
        if not access_token:
            raise HTTPException(
                status_code=401,
                detail=f"No valid {PROVIDER} access token available. Please reconnect.",
            )

        # Expose the valid token for downstream codeBlocks
        # Nested namespace (preferred, supports multiple integrations on one app):
        #   request.state.integration.<provider>.token
        integration_ns = getattr(request.state, "integration", None)
        if integration_ns is None:
            integration_ns = type("IntegrationState", (), {})()
            request.state.integration = integration_ns
        provider_ns = getattr(integration_ns, PROVIDER, None)
        if provider_ns is None:
            provider_ns = type("IntegrationState", (), {})()
            setattr(integration_ns, PROVIDER, provider_ns)
        provider_ns.token = access_token

        # Legacy flat aliases (kept for one release as a rollback path; safe to remove later)
        request.state.integration_token = access_token
        request.state.integration_provider = PROVIDER

        logger.debug(
            "[calendar-int.mw] token.attached | provider={!r} set_as=request.state.integration.{}.token "
            "token_present={} masked={}",
            PROVIDER,
            PROVIDER,
            bool(access_token),
            _mask(access_token),
        )

        return {
            # Backward-compatible alias: many sheets API JSON blocks expect
            # `request.state.access_token`.
            "access_token": access_token,
            "integration_token": access_token,
            "integration_provider": PROVIDER,
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Middleware error: {str(e)}")


# Middleware Group Dependency Functions


async def default_dependency(request: Request) -> Dict[str, Any]:
    """
    Dependency function for middleware group: default
    Executes all middlewares in the group in sequence
    """
    result = {}

    # Execute cors_middleware
    middleware_result = await cors_middleware(request)
    if isinstance(middleware_result, dict):
        result.update(middleware_result)
        # Store middleware variables in request.state for API handlers to access
        for key, value in middleware_result.items():
            setattr(request.state, key, value)

    return result


async def google_calendar_integration_platform_google_calendar_integration_integration_group_dependency(
    request: Request,
) -> Dict[str, Any]:
    """
    Dependency function for middleware group: google_calendar_integration_platform_google_calendar_integration_integration_group
    Executes all middlewares in the group in sequence
    """
    result = {}

    # Execute calendar_integration_middleware
    middleware_result = await calendar_integration_middleware(request)
    if isinstance(middleware_result, dict):
        result.update(middleware_result)
        # Store middleware variables in request.state for API handlers to access
        for key, value in middleware_result.items():
            setattr(request.state, key, value)

    return result
