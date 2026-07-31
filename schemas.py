from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class MaysonIntegrations(BaseModel):
    provider: str
    access_token: str
    token_type: str
    refresh_token: Optional[str]=None
    expires_in: Optional[Union[int, float]]=None
    expires_at: datetime.time
    scope: Optional[str]=None
    token_metadata: Optional[str]=None
    is_active: int
    connected_at: datetime.time
    updated_at: datetime.time


class ReadMaysonIntegrations(BaseModel):
    provider: str
    access_token: str
    token_type: str
    refresh_token: Optional[str]=None
    expires_in: Optional[Union[int, float]]=None
    expires_at: datetime.time
    scope: Optional[str]=None
    token_metadata: Optional[str]=None
    is_active: int
    connected_at: datetime.time
    updated_at: datetime.time
    class Config:
        from_attributes = True


class Tasks(BaseModel):
    user_id: Optional[Union[int, float]]=None
    title: str
    is_completed: int
    priority: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadTasks(BaseModel):
    user_id: Optional[Union[int, float]]=None
    title: str
    is_completed: int
    priority: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PutCalendarIntegrationIntegrationCalendarEventsUpdate(BaseModel):
    calendar_id: str = Field(..., max_length=255)
    event_id: str = Field(..., max_length=255)
    google_event_body: Any = Field(...)
    alwaysIncludeEmail: Optional[bool]=None
    conferenceDataVersion: Optional[Union[int, float]]=None
    maxAttendees: Optional[Union[int, float]]=None
    sendUpdates: Optional[str]=None
    supportsAttachments: Optional[bool]=None

    class Config:
        from_attributes = True



class PostCalendarIntegrationIntegrationCalendarEventsMove(BaseModel):
    destination: str = Field(..., max_length=255)
    sendUpdates: Optional[str]=None
    calendar_id: Union[int, float] = Field(...)
    event_id: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostCalendarIntegrationIntegrationCalendarImportEvent(BaseModel):
    event_json: Any = Field(...)
    conferenceDataVersion: Optional[Union[int, float]]=None
    supportsAttachments: Optional[str]=None
    calendar_id: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostCalendarIntegrationIntegrationCalendarEventsWatch(BaseModel):
    id: str = Field(..., max_length=255)
    type: str = Field(..., max_length=255)
    address: str = Field(..., max_length=255)
    expiration: Optional[Union[int, float]]=None
    token: Optional[str]=None
    alwaysIncludeEmail: Optional[bool]=None
    maxAttendees: Optional[Union[int, float]]=None
    maxResults: Optional[Union[int, float]]=None
    pageToken: Optional[str]=None
    showDeleted: Optional[bool]=None
    singleEvents: Optional[bool]=None
    syncToken: Optional[str]=None
    timeMax: Optional[str]=None
    timeMin: Optional[str]=None
    updatedMin: Optional[str]=None
    calendar_id: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostCalendarIntegrationIntegrationCalendarEvents(BaseModel):
    body: Any = Field(...)

    class Config:
        from_attributes = True



class PostCalendarIntegrationIntegrationCalendarQuickAdd(BaseModel):
    calendar_id: str = Field(..., max_length=255)
    text: str = Field(..., max_length=1000)
    sendUpdates: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTasks(BaseModel):
    user_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=255)
    is_completed: Union[int, float] = Field(...)
    priority: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTasksId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=255)
    is_completed: Union[int, float] = Field(...)
    priority: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetCalendarIntegrationIntegrationCalendarListEventsQueryParams(BaseModel):
    """Query parameter validation for get_calendar_integration_integration_calendar_list_events"""
    calendar_id: Optional[str] = Field(None)
    timeMin: Optional[str] = Field(None)
    timeMax: Optional[str] = Field(None)
    singleEvents: Optional[bool] = Field(None)
    orderBy: Optional[str] = Field(None)
    maxResults: Optional[Union[int, float]] = Field(None)
    pageToken: Optional[str] = Field(None)
    showDeleted: Optional[bool] = Field(None)
    updatedMin: Optional[str] = Field(None)
    q: Optional[str] = Field(None)

    class Config:
        populate_by_name = True


class GetCalendarIntegrationIntegrationCalendarEventProxyQueryParams(BaseModel):
    """Query parameter validation for get_calendar_integration_integration_calendar_event_proxy"""
    calendar_id: Optional[str] = Field(None)
    event_id: Optional[str] = Field(None)
    timeZone: Optional[str] = Field(None)
    alwaysIncludeEmail: Optional[bool] = Field(None)
    maxAttendees: Optional[Union[int, float]] = Field(None)
    supportsAttachments: Optional[bool] = Field(None)

    class Config:
        populate_by_name = True


class GetCalendarIntegrationIntegrationCalendarInstancesQueryParams(BaseModel):
    """Query parameter validation for get_calendar_integration_integration_calendar_instances"""
    calendar_id: Optional[str] = Field(None)
    event_id: Optional[str] = Field(None)
    alwaysIncludeEmail: Optional[bool] = Field(None)
    maxAttendees: Optional[Union[int, float]] = Field(None)
    originalStart: Optional[str] = Field(None)
    showDeleted: Optional[bool] = Field(None)
    timeMax: Optional[str] = Field(None)
    timeMin: Optional[str] = Field(None)
    timeZone: Optional[str] = Field(None)

    class Config:
        populate_by_name = True


class PostCalendarIntegrationIntegrationCalendarEventsQueryParams(BaseModel):
    """Query parameter validation for post_calendar_integration_integration_calendar_events"""
    calendar_id: Optional[str] = Field(None)
    event_id: Optional[str] = Field(None)
    alwaysIncludeEmail: Optional[bool] = Field(None)
    conferenceDataVersion: Optional[Union[int, float]] = Field(None)
    maxAttendees: Optional[Union[int, float]] = Field(None)
    sendUpdates: Optional[str] = Field(None)
    supportsAttachments: Optional[bool] = Field(None)

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTasksIdQueryParams(BaseModel):
    """Query parameter validation for get_tasks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTasksIdQueryParams(BaseModel):
    """Query parameter validation for delete_tasks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
