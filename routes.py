from fastapi import APIRouter, Request, Depends, HTTPException, UploadFile, Query, Form, File
from sqlalchemy.orm import Session
from typing import List, Annotated, Optional
import service, models, schemas
from database import SessionLocal
from middleware.application_middleware import default_dependency, google_calendar_integration_platform_google_calendar_integration_integration_group_dependency


router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get('/users/')
async def get_users(request: Request, db: Session = Depends(get_db), protected_deps_1: dict = Depends(default_dependency),  ):
    try:
        return await service.get_users(request, db)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.put('/calendar_integration/integration/calendar/events/update')
async def put_calendar_integration_integration_calendar_events_update(request: Request, raw_data: schemas.PutCalendarIntegrationIntegrationCalendarEventsUpdate, db: Session = Depends(get_db), protected_deps_1: dict = Depends(google_calendar_integration_platform_google_calendar_integration_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.put_calendar_integration_integration_calendar_events_update(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.get('/calendar_integration/integration/calendar/list-events')
async def get_calendar_integration_integration_calendar_list_events(request: Request, query: schemas.GetCalendarIntegrationIntegrationCalendarListEventsQueryParams = Depends(), db: Session = Depends(get_db), protected_deps_1: dict = Depends(google_calendar_integration_platform_google_calendar_integration_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.get_calendar_integration_integration_calendar_list_events(request, db, query.calendar_id, query.timeMin, query.timeMax, query.singleEvents, query.orderBy, query.maxResults, query.pageToken, query.showDeleted, query.updatedMin, query.q)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.post('/calendar_integration/integration/calendar/events/move')
async def post_calendar_integration_integration_calendar_events_move(request: Request, raw_data: schemas.PostCalendarIntegrationIntegrationCalendarEventsMove, db: Session = Depends(get_db), protected_deps_1: dict = Depends(google_calendar_integration_platform_google_calendar_integration_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.post_calendar_integration_integration_calendar_events_move(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.post('/calendar_integration/integration/calendar/import-event')
async def post_calendar_integration_integration_calendar_import_event(request: Request, raw_data: schemas.PostCalendarIntegrationIntegrationCalendarImportEvent, db: Session = Depends(get_db), protected_deps_1: dict = Depends(google_calendar_integration_platform_google_calendar_integration_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.post_calendar_integration_integration_calendar_import_event(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.post('/calendar_integration/integration/calendar/events/watch')
async def post_calendar_integration_integration_calendar_events_watch(request: Request, raw_data: schemas.PostCalendarIntegrationIntegrationCalendarEventsWatch, db: Session = Depends(get_db), protected_deps_1: dict = Depends(google_calendar_integration_platform_google_calendar_integration_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.post_calendar_integration_integration_calendar_events_watch(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.get('/calendar_integration/integration/calendar/event_proxy')
async def get_calendar_integration_integration_calendar_event_proxy(request: Request, query: schemas.GetCalendarIntegrationIntegrationCalendarEventProxyQueryParams = Depends(), db: Session = Depends(get_db), protected_deps_1: dict = Depends(google_calendar_integration_platform_google_calendar_integration_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.get_calendar_integration_integration_calendar_event_proxy(request, db, query.calendar_id, query.event_id, query.timeZone, query.alwaysIncludeEmail, query.maxAttendees, query.supportsAttachments)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.get('/calendar_integration/integration/calendar/instances')
async def get_calendar_integration_integration_calendar_instances(request: Request, query: schemas.GetCalendarIntegrationIntegrationCalendarInstancesQueryParams = Depends(), db: Session = Depends(get_db), protected_deps_1: dict = Depends(google_calendar_integration_platform_google_calendar_integration_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.get_calendar_integration_integration_calendar_instances(request, db, query.calendar_id, query.event_id, query.alwaysIncludeEmail, query.maxAttendees, query.originalStart, query.showDeleted, query.timeMax, query.timeMin, query.timeZone)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.post('/calendar_integration/integration/calendar/events')
async def post_calendar_integration_integration_calendar_events(request: Request, raw_data: schemas.PostCalendarIntegrationIntegrationCalendarEvents, db: Session = Depends(get_db), protected_deps_1: dict = Depends(google_calendar_integration_platform_google_calendar_integration_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.post_calendar_integration_integration_calendar_events(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.post('/calendar_integration/integration/calendar/quick-add')
async def post_calendar_integration_integration_calendar_quick_add(request: Request, raw_data: schemas.PostCalendarIntegrationIntegrationCalendarQuickAdd, db: Session = Depends(get_db), protected_deps_1: dict = Depends(google_calendar_integration_platform_google_calendar_integration_integration_group_dependency), protected_deps_2: dict = Depends(default_dependency),  ):
    try:
        return await service.post_calendar_integration_integration_calendar_quick_add(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.get('/tasks/')
async def get_tasks(request: Request, db: Session = Depends(get_db), protected_deps_1: dict = Depends(default_dependency),  ):
    try:
        return await service.get_tasks(request, db)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.get('/users/id/')
async def get_users_id(request: Request, query: schemas.GetUsersIdQueryParams = Depends(), db: Session = Depends(get_db), protected_deps_1: dict = Depends(default_dependency),  ):
    try:
        return await service.get_users_id(request, db, query.id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.post('/users/')
async def post_users(request: Request, raw_data: schemas.PostUsers, db: Session = Depends(get_db), protected_deps_1: dict = Depends(default_dependency),  ):
    try:
        return await service.post_users(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.put('/users/id/')
async def put_users_id(request: Request, raw_data: schemas.PutUsersId, db: Session = Depends(get_db), protected_deps_1: dict = Depends(default_dependency),  ):
    try:
        return await service.put_users_id(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.delete('/users/id/')
async def delete_users_id(request: Request, query: schemas.DeleteUsersIdQueryParams = Depends(), db: Session = Depends(get_db), protected_deps_1: dict = Depends(default_dependency),  ):
    try:
        return await service.delete_users_id(request, db, query.id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.get('/tasks/id/')
async def get_tasks_id(request: Request, query: schemas.GetTasksIdQueryParams = Depends(), db: Session = Depends(get_db), protected_deps_1: dict = Depends(default_dependency),  ):
    try:
        return await service.get_tasks_id(request, db, query.id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.post('/tasks/')
async def post_tasks(request: Request, raw_data: schemas.PostTasks, db: Session = Depends(get_db), protected_deps_1: dict = Depends(default_dependency),  ):
    try:
        return await service.post_tasks(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.put('/tasks/id/')
async def put_tasks_id(request: Request, raw_data: schemas.PutTasksId, db: Session = Depends(get_db), protected_deps_1: dict = Depends(default_dependency),  ):
    try:
        return await service.put_tasks_id(request, db, raw_data)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

@router.delete('/tasks/id/')
async def delete_tasks_id(request: Request, query: schemas.DeleteTasksIdQueryParams = Depends(), db: Session = Depends(get_db), protected_deps_1: dict = Depends(default_dependency),  ):
    try:
        return await service.delete_tasks_id(request, db, query.id)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

