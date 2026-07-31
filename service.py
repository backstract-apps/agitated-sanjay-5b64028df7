from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def put_calendar_integration_integration_calendar_events_update(
    request: Request,
    db: Session,
    raw_data: schemas.PutCalendarIntegrationIntegrationCalendarEventsUpdate,
):
    calendar_id: str = raw_data.calendar_id
    event_id: str = raw_data.event_id
    google_event_body: dict = raw_data.google_event_body
    alwaysIncludeEmail: bool = raw_data.alwaysIncludeEmail
    conferenceDataVersion: Union[int, float] = raw_data.conferenceDataVersion
    maxAttendees: Union[int, float] = raw_data.maxAttendees
    sendUpdates: str = raw_data.sendUpdates
    supportsAttachments: bool = raw_data.supportsAttachments

    # Resolve token, validate inputs, and call Google Calendar API
    import httpx
    from fastapi import HTTPException

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _calendar_ns = (
            getattr(_integration_ns, "calendar", None) if _integration_ns else None
        )
        token = getattr(_calendar_ns, "token", None) if _calendar_ns else None
        if not token:
            raise HTTPException(
                status_code=401, detail="Google Calendar integration is not connected"
            )

        if not calendar_id:
            calendar_id = "primary"
        if not event_id:
            raise HTTPException(status_code=400, detail="event_id is required")
        if not google_event_body:
            raise HTTPException(status_code=400, detail="google_event_body is required")

        params = {}
        if alwaysIncludeEmail is not None:
            params["alwaysIncludeEmail"] = alwaysIncludeEmail
        if conferenceDataVersion is not None:
            params["conferenceDataVersion"] = conferenceDataVersion
        if maxAttendees is not None:
            params["maxAttendees"] = maxAttendees
        if sendUpdates is not None:
            params["sendUpdates"] = sendUpdates
        if supportsAttachments is not None:
            params["supportsAttachments"] = supportsAttachments

        async with httpx.AsyncClient() as client:
            api_response = await client.put(
                f"https://www.googleapis.com/calendar/v3/calendars/{calendar_id}/events/{event_id}",
                headers={
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json",
                },
                params=params,
                json=google_event_body,
            )
        if api_response.status_code >= 400:
            error_detail = (
                api_response.json()
                if api_response.headers.get("content-type") == "application/json"
                else api_response.text
            )
            raise HTTPException(
                status_code=api_response.status_code,
                detail={"data": {"result": error_detail}},
            )

        calendar_response = api_response.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success",
        "data": {"calendar_response": calendar_response},
    }
    return res


async def get_calendar_integration_integration_calendar_list_events(
    request: Request,
    db: Session,
    calendar_id: str,
    timeMin: str = None,
    timeMax: str = None,
    singleEvents: bool = None,
    orderBy: str = None,
    maxResults: Union[int, float] = None,
    pageToken: str = None,
    showDeleted: bool = None,
    updatedMin: str = None,
    q: str = None,
):

    # List all configured Google Calendar integrations
    import httpx
    from fastapi import HTTPException

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _calendar_ns = (
            getattr(_integration_ns, "calendar", None) if _integration_ns else None
        )
        token = getattr(_calendar_ns, "token", None) if _calendar_ns else None
        if not token:
            raise HTTPException(
                status_code=401, detail="Google Calendar integration is not connected"
            )

        params = {
            "timeMin": "2026-07-31T00:00:00Z",
            "singleEvents": "true",
            "orderBy": "startTime",
            "maxResults": 10,
        }
        if timeMin is not None:
            params["timeMin"] = timeMin
        if singleEvents is not None:
            params["singleEvents"] = singleEvents
        if orderBy is not None:
            params["orderBy"] = orderBy
        if maxResults is not None:
            params["maxResults"] = maxResults
        if pageToken:
            params["pageToken"] = pageToken
        if showDeleted is not None:
            params["showDeleted"] = showDeleted
        if timeMax is not None:
            params["timeMax"] = timeMax
        if updatedMin is not None:
            params["updatedMin"] = updatedMin
        if q:
            params["q"] = q
        if not calendar_id:
            calendar_id = "primary"

        async with httpx.AsyncClient() as client:
            api_response = await client.get(
                f"https://www.googleapis.com/calendar/v3/calendars/{calendar_id}/events",
                headers={
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json",
                },
                params=params,
            )
        if api_response.status_code >= 400:
            error_detail = (
                api_response.json()
                if api_response.headers.get("content-type") == "application/json"
                else api_response.text
            )
            raise HTTPException(
                status_code=api_response.status_code,
                detail={"data": {"result": error_detail}},
            )

        data = api_response.json()
        events = data.get("items", [])
        calendar_response = {"items": events}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success",
        "data": {"calendar_response": calendar_response},
    }
    return res


async def post_calendar_integration_integration_calendar_events_move(
    request: Request,
    db: Session,
    raw_data: schemas.PostCalendarIntegrationIntegrationCalendarEventsMove,
):
    destination: str = raw_data.destination
    sendUpdates: str = raw_data.sendUpdates
    calendar_id: Union[int, float] = raw_data.calendar_id
    event_id: Union[int, float] = raw_data.event_id

    # Resolve token, validate inputs, and call Google Calendar move endpoint
    import httpx
    from fastapi import HTTPException

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _calendar_ns = (
            getattr(_integration_ns, "calendar", None) if _integration_ns else None
        )
        token = getattr(_calendar_ns, "token", None) if _calendar_ns else None
        if not token:
            raise HTTPException(
                status_code=401, detail="Google Calendar integration is not connected"
            )

        if not calendar_id:
            calendar_id = "primary"
        if not event_id:
            raise HTTPException(status_code=400, detail="event_id is required")
        if not destination:
            raise HTTPException(
                status_code=400, detail="destination query param is required"
            )

        params = {
            "destination": destination,
            "sendUpdates": sendUpdates if sendUpdates else "all",
        }

        async with httpx.AsyncClient() as client:
            api_response = await client.post(
                f"https://www.googleapis.com/calendar/v3/calendars/{calendar_id}/events/{event_id}/move",
                headers={"Authorization": f"Bearer {token}"},
                params=params,
            )
        if api_response.status_code >= 400:
            error_detail = (
                api_response.json()
                if api_response.headers.get("content-type") == "application/json"
                else api_response.text
            )
            raise HTTPException(
                status_code=api_response.status_code,
                detail={"data": {"result": error_detail}},
            )

        calendar_response = api_response.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success",
        "data": {"calendar_response": calendar_response},
    }
    return res


async def post_calendar_integration_integration_calendar_import_event(
    request: Request,
    db: Session,
    raw_data: schemas.PostCalendarIntegrationIntegrationCalendarImportEvent,
):
    event_json: dict = raw_data.event_json
    conferenceDataVersion: Union[int, float] = raw_data.conferenceDataVersion
    supportsAttachments: str = raw_data.supportsAttachments
    calendar_id: Union[int, float] = raw_data.calendar_id

    # Resolve token, validate inputs, and call Google Calendar import endpoint
    import httpx
    from fastapi import HTTPException

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _calendar_ns = (
            getattr(_integration_ns, "calendar", None) if _integration_ns else None
        )
        token = getattr(_calendar_ns, "token", None) if _calendar_ns else None
        if not token:
            raise HTTPException(
                status_code=401, detail="Google Calendar integration is not connected"
            )

        if not calendar_id:
            calendar_id = "primary"
        if not event_json:
            raise HTTPException(status_code=400, detail="event_json is required")

        params = {}
        if conferenceDataVersion is not None:
            params["conferenceDataVersion"] = conferenceDataVersion
        if supportsAttachments is not None:
            params["supportsAttachments"] = supportsAttachments

        async with httpx.AsyncClient() as client:
            api_response = await client.post(
                f"https://www.googleapis.com/calendar/v3/calendars/{calendar_id}/events/import",
                headers={
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json",
                },
                params=params,
                json=event_json,
            )
        if api_response.status_code >= 400:
            error_detail = (
                api_response.json()
                if api_response.headers.get("content-type") == "application/json"
                else api_response.text
            )
            raise HTTPException(
                status_code=api_response.status_code,
                detail={"data": {"result": error_detail}},
            )

        calendar_response = api_response.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success",
        "data": {"calendar_response": calendar_response},
    }
    return res


async def post_calendar_integration_integration_calendar_events_watch(
    request: Request,
    db: Session,
    raw_data: schemas.PostCalendarIntegrationIntegrationCalendarEventsWatch,
):
    id: str = raw_data.id
    type: str = raw_data.type
    address: str = raw_data.address
    expiration: Union[int, float] = raw_data.expiration
    token: str = raw_data.token
    alwaysIncludeEmail: bool = raw_data.alwaysIncludeEmail
    maxAttendees: Union[int, float] = raw_data.maxAttendees
    maxResults: Union[int, float] = raw_data.maxResults
    pageToken: str = raw_data.pageToken
    showDeleted: bool = raw_data.showDeleted
    singleEvents: bool = raw_data.singleEvents
    syncToken: str = raw_data.syncToken
    timeMax: str = raw_data.timeMax
    timeMin: str = raw_data.timeMin
    updatedMin: str = raw_data.updatedMin
    calendar_id: Union[int, float] = raw_data.calendar_id

    # Resolve token, validate inputs, and call Google Calendar watch endpoint
    import httpx
    from fastapi import HTTPException

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _calendar_ns = (
            getattr(_integration_ns, "calendar", None) if _integration_ns else None
        )
        token = getattr(_calendar_ns, "token", None) if _calendar_ns else None
        if not token:
            raise HTTPException(
                status_code=401, detail="Google Calendar integration is not connected"
            )

        if not calendar_id:
            calendar_id = "primary"
        if not id:
            raise HTTPException(status_code=400, detail="id is required")
        if not type:
            raise HTTPException(status_code=400, detail="type is required")
        if not address:
            raise HTTPException(status_code=400, detail="address is required")

        params = {}
        if alwaysIncludeEmail is not None:
            params["alwaysIncludeEmail"] = alwaysIncludeEmail
        if maxAttendees is not None:
            params["maxAttendees"] = maxAttendees
        if maxResults is not None:
            params["maxResults"] = maxResults
        if pageToken is not None:
            params["pageToken"] = pageToken
        if showDeleted is not None:
            params["showDeleted"] = showDeleted
        if singleEvents is not None:
            params["singleEvents"] = singleEvents
        if syncToken is not None:
            params["syncToken"] = syncToken
        if timeMax is not None:
            params["timeMax"] = timeMax
        if timeMin is not None:
            params["timeMin"] = timeMin
        if updatedMin is not None:
            params["updatedMin"] = updatedMin

        body = {"id": id, "type": type, "address": address}
        if expiration is not None:
            body["expiration"] = expiration
        if token is not None:
            body["token"] = token

        async with httpx.AsyncClient() as client:
            api_response = await client.post(
                f"https://www.googleapis.com/calendar/v3/calendars/{calendar_id}/events/watch",
                headers={
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json",
                },
                params=params,
                json=body,
            )
        if api_response.status_code >= 400:
            error_detail = (
                api_response.json()
                if api_response.headers.get("content-type") == "application/json"
                else api_response.text
            )
            raise HTTPException(
                status_code=api_response.status_code,
                detail={"data": {"result": error_detail}},
            )

        calendar_response = api_response.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success",
        "data": {"calendar_response": calendar_response},
    }
    return res


async def get_calendar_integration_integration_calendar_event_proxy(
    request: Request,
    db: Session,
    calendar_id: str,
    event_id: str,
    timeZone: str = None,
    alwaysIncludeEmail: bool = None,
    maxAttendees: Union[int, float] = None,
    supportsAttachments: bool = None,
):

    # Resolve token, validate inputs, and call Google Calendar API
    import httpx
    from fastapi import HTTPException

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _calendar_ns = (
            getattr(_integration_ns, "calendar", None) if _integration_ns else None
        )
        token = getattr(_calendar_ns, "token", None) if _calendar_ns else None
        if not token:
            raise HTTPException(
                status_code=401, detail="Google Calendar integration is not connected"
            )

        if not calendar_id:
            calendar_id = "primary"
        if not event_id:
            raise HTTPException(status_code=400, detail="event_id is required")

        params = {}
        if timeZone is not None:
            params["timeZone"] = timeZone
        if alwaysIncludeEmail is not None:
            params["alwaysIncludeEmail"] = alwaysIncludeEmail
        if maxAttendees is not None:
            params["maxAttendees"] = maxAttendees
        if supportsAttachments is not None:
            params["supportsAttachments"] = supportsAttachments

        async with httpx.AsyncClient() as client:
            api_response = await client.get(
                f"https://www.googleapis.com/calendar/v3/calendars/{calendar_id}/events/{event_id}",
                headers={"Authorization": f"Bearer {token}"},
                params=params,
            )
        if api_response.status_code >= 400:
            error_detail = (
                api_response.json()
                if api_response.headers.get("content-type") == "application/json"
                else api_response.text
            )
            raise HTTPException(
                status_code=api_response.status_code,
                detail={"data": {"result": error_detail}},
            )

        calendar_response = api_response.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success",
        "data": {"calendar_response": calendar_response},
    }
    return res


async def get_calendar_integration_integration_calendar_instances(
    request: Request,
    db: Session,
    calendar_id: str,
    event_id: str,
    alwaysIncludeEmail: bool = None,
    maxAttendees: Union[int, float] = None,
    originalStart: str = None,
    showDeleted: bool = None,
    timeMax: str = None,
    timeMin: str = None,
    timeZone: str = None,
):

    # Resolve token, validate inputs, and call Google Calendar API
    import httpx
    from fastapi import HTTPException

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _calendar_ns = (
            getattr(_integration_ns, "calendar", None) if _integration_ns else None
        )
        token = getattr(_calendar_ns, "token", None) if _calendar_ns else None
        if not token:
            raise HTTPException(
                status_code=401, detail="Google Calendar integration is not connected"
            )

        if not calendar_id:
            calendar_id = "primary"
        if not event_id:
            raise HTTPException(status_code=400, detail="event_id is required")

        params = {}
        if alwaysIncludeEmail is not None:
            params["alwaysIncludeEmail"] = alwaysIncludeEmail
        if maxAttendees is not None:
            params["maxAttendees"] = maxAttendees
        if originalStart is not None:
            params["originalStart"] = originalStart
        if showDeleted is not None:
            params["showDeleted"] = showDeleted
        if timeMax is not None:
            params["timeMax"] = timeMax
        if timeMin is not None:
            params["timeMin"] = timeMin
        if timeZone is not None:
            params["timeZone"] = timeZone

        async with httpx.AsyncClient() as client:
            api_response = await client.get(
                f"https://www.googleapis.com/calendar/v3/calendars/{calendar_id}/events/{event_id}/instances",
                headers={
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json",
                },
                params=params,
            )
        if api_response.status_code >= 400:
            error_detail = (
                api_response.json()
                if api_response.headers.get("content-type") == "application/json"
                else api_response.text
            )
            raise HTTPException(
                status_code=api_response.status_code,
                detail={"data": {"result": error_detail}},
            )

        calendar_response = api_response.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success",
        "data": {"calendar_response": calendar_response},
    }
    return res


async def post_calendar_integration_integration_calendar_events(
    request: Request,
    db: Session,
    raw_data: schemas.PostCalendarIntegrationIntegrationCalendarEvents,
    calendar_id: str,
    event_id: str,
    alwaysIncludeEmail: bool = None,
    conferenceDataVersion: Union[int, float] = None,
    maxAttendees: Union[int, float] = None,
    sendUpdates: str = None,
    supportsAttachments: bool = None,
):
    body: dict = raw_data.body

    # Resolve token, validate inputs, and call Google Calendar API
    import httpx
    from fastapi import HTTPException

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _calendar_ns = (
            getattr(_integration_ns, "calendar", None) if _integration_ns else None
        )
        token = getattr(_calendar_ns, "token", None) if _calendar_ns else None
        if not token:
            raise HTTPException(
                status_code=401, detail="Google Calendar integration is not connected"
            )

        if not calendar_id:
            calendar_id = "primary"
        if not event_id:
            raise HTTPException(status_code=400, detail="event_id is required")
        if not body:
            raise HTTPException(status_code=400, detail="body is required")

        params = {}
        if alwaysIncludeEmail is not None:
            params["alwaysIncludeEmail"] = alwaysIncludeEmail
        if conferenceDataVersion is not None:
            params["conferenceDataVersion"] = conferenceDataVersion
        if maxAttendees is not None:
            params["maxAttendees"] = maxAttendees
        if sendUpdates is not None:
            params["sendUpdates"] = sendUpdates
        if supportsAttachments is not None:
            params["supportsAttachments"] = supportsAttachments

        async with httpx.AsyncClient() as client:
            api_response = await client.patch(
                f"https://www.googleapis.com/calendar/v3/calendars/{calendar_id}/events/{event_id}",
                headers={
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json",
                },
                params=params,
                json=body,
            )
        if api_response.status_code >= 400:
            error_detail = (
                api_response.json()
                if api_response.headers.get("content-type") == "application/json"
                else api_response.text
            )
            raise HTTPException(
                status_code=api_response.status_code,
                detail={"data": {"result": error_detail}},
            )

        calendar_response = api_response.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success",
        "data": {"calendar_response": calendar_response},
    }
    return res


async def post_calendar_integration_integration_calendar_quick_add(
    request: Request,
    db: Session,
    raw_data: schemas.PostCalendarIntegrationIntegrationCalendarQuickAdd,
):
    calendar_id: str = raw_data.calendar_id
    text: str = raw_data.text
    sendUpdates: str = raw_data.sendUpdates

    # Resolve token, validate inputs, and call quickAdd endpoint
    import httpx
    from fastapi import HTTPException

    try:
        _integration_ns = getattr(request.state, "integration", None)
        _calendar_ns = (
            getattr(_integration_ns, "calendar", None) if _integration_ns else None
        )
        token = getattr(_calendar_ns, "token", None) if _calendar_ns else None
        if not token:
            raise HTTPException(
                status_code=401, detail="Google Calendar integration is not connected"
            )

        if not calendar_id:
            calendar_id = "primary"
        if not text:
            raise HTTPException(status_code=400, detail="text is required")

        params = {"text": text}
        if sendUpdates is not None:
            params["sendUpdates"] = sendUpdates

        async with httpx.AsyncClient() as client:
            api_response = await client.post(
                f"https://www.googleapis.com/calendar/v3/calendars/{calendar_id}/events/quickAdd",
                headers={
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json",
                },
                params=params,
            )
        if api_response.status_code >= 400:
            error_detail = (
                api_response.json()
                if api_response.headers.get("content-type") == "application/json"
                else api_response.text
            )
            raise HTTPException(
                status_code=api_response.status_code,
                detail={"data": {"result": error_detail}},
            )

        calendar_response = api_response.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "Success",
        "data": {"calendar_response": calendar_response},
    }
    return res


async def get_tasks(
    request: Request,
    db: Session,
):

    query = db.query(models.Tasks)

    tasks_all = query.all()
    tasks_all = (
        [new_data.to_dict() for new_data in tasks_all] if tasks_all else tasks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_all": tasks_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_tasks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Tasks)
    query = query.filter(and_(models.Tasks.id == id))

    tasks_one = query.first()

    tasks_one = (
        (tasks_one.to_dict() if hasattr(tasks_one, "to_dict") else vars(tasks_one))
        if tasks_one
        else tasks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_one": tasks_one},
    }
    return res


async def post_tasks(
    request: Request,
    db: Session,
    raw_data: schemas.PostTasks,
):
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    is_completed: Union[int, float] = raw_data.is_completed
    priority: str = raw_data.priority
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "user_id": user_id,
        "priority": priority,
        "is_completed": is_completed,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_tasks = models.Tasks(**record_to_be_added)
    db.add(new_tasks)
    db.commit()
    db.refresh(new_tasks)
    tasks_inserted_record = new_tasks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_inserted_record": tasks_inserted_record},
    }
    return res


async def put_tasks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTasksId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    is_completed: Union[int, float] = raw_data.is_completed
    priority: str = raw_data.priority
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Tasks)
    query = query.filter(and_(models.Tasks.id == id))
    tasks_edited_record = query.first()

    if tasks_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "user_id": user_id,
            "priority": priority,
            "is_completed": is_completed,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(tasks_edited_record, key, value)

        db.commit()

        db.refresh(tasks_edited_record)

        tasks_edited_record = (
            tasks_edited_record.to_dict()
            if hasattr(tasks_edited_record, "to_dict")
            else vars(tasks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_edited_record": tasks_edited_record},
    }
    return res


async def delete_tasks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Tasks)
    query = query.filter(and_(models.Tasks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        tasks_deleted = record_to_delete.to_dict()
    else:
        tasks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tasks_deleted": tasks_deleted},
    }
    return res
