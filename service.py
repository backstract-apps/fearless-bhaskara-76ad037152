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


async def get_holidays(
    request: Request,
    db: Session,
):

    query = db.query(models.Holidays)

    holidays_all = query.all()
    holidays_all = (
        [new_data.to_dict() for new_data in holidays_all]
        if holidays_all
        else holidays_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"holidays_all": holidays_all},
    }
    return res


async def get_holidays_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Holidays)
    query = query.filter(and_(models.Holidays.id == id))

    holidays_one = query.first()

    holidays_one = (
        (
            holidays_one.to_dict()
            if hasattr(holidays_one, "to_dict")
            else vars(holidays_one)
        )
        if holidays_one
        else holidays_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"holidays_one": holidays_one},
    }
    return res


async def post_holidays(
    request: Request,
    db: Session,
    raw_data: schemas.PostHolidays,
):
    name: str = raw_data.name
    holiday_date_dt: str = convert_to_datetime(raw_data.holiday_date_dt)
    scope: str = raw_data.scope
    department_id: Union[int, float] = raw_data.department_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "scope": scope,
        "created_at_dt": created_at_dt,
        "department_id": department_id,
        "holiday_date_dt": holiday_date_dt,
    }
    new_holidays = models.Holidays(**record_to_be_added)
    db.add(new_holidays)
    db.commit()
    db.refresh(new_holidays)
    holidays_inserted_record = new_holidays.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"holidays_inserted_record": holidays_inserted_record},
    }
    return res


async def get_students(
    request: Request,
    db: Session,
):

    query = db.query(models.Students)

    students_all = query.all()
    students_all = (
        [new_data.to_dict() for new_data in students_all]
        if students_all
        else students_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"students_all": students_all},
    }
    return res


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
    }
    return res


async def get_semesters(
    request: Request,
    db: Session,
):

    query = db.query(models.Semesters)

    semesters_all = query.all()
    semesters_all = (
        [new_data.to_dict() for new_data in semesters_all]
        if semesters_all
        else semesters_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"semesters_all": semesters_all},
    }
    return res


async def get_semesters_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Semesters)
    query = query.filter(and_(models.Semesters.id == id))

    semesters_one = query.first()

    semesters_one = (
        (
            semesters_one.to_dict()
            if hasattr(semesters_one, "to_dict")
            else vars(semesters_one)
        )
        if semesters_one
        else semesters_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"semesters_one": semesters_one},
    }
    return res


async def post_semesters(
    request: Request,
    db: Session,
    raw_data: schemas.PostSemesters,
):
    name: str = raw_data.name
    academic_year_id: Union[int, float] = raw_data.academic_year_id
    start_date_dt: str = convert_to_datetime(raw_data.start_date_dt)
    end_date_dt: str = convert_to_datetime(raw_data.end_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "end_date_dt": end_date_dt,
        "created_at_dt": created_at_dt,
        "start_date_dt": start_date_dt,
        "academic_year_id": academic_year_id,
    }
    new_semesters = models.Semesters(**record_to_be_added)
    db.add(new_semesters)
    db.commit()
    db.refresh(new_semesters)
    semesters_inserted_record = new_semesters.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"semesters_inserted_record": semesters_inserted_record},
    }
    return res


async def get_timetables(
    request: Request,
    db: Session,
):

    query = db.query(models.Timetables)

    timetables_all = query.all()
    timetables_all = (
        [new_data.to_dict() for new_data in timetables_all]
        if timetables_all
        else timetables_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"timetables_all": timetables_all},
    }
    return res


async def get_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.Notifications)

    notifications_all = query.all()
    notifications_all = (
        [new_data.to_dict() for new_data in notifications_all]
        if notifications_all
        else notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_all": notifications_all},
    }
    return res


async def get_courses(
    request: Request,
    db: Session,
):

    query = db.query(models.Courses)

    courses_all = query.all()
    courses_all = (
        [new_data.to_dict() for new_data in courses_all] if courses_all else courses_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"courses_all": courses_all},
    }
    return res


async def get_faculty(
    request: Request,
    db: Session,
):

    query = db.query(models.Faculty)

    faculty_all = query.all()
    faculty_all = (
        [new_data.to_dict() for new_data in faculty_all] if faculty_all else faculty_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"faculty_all": faculty_all},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJpc29kZWdyZWVjb2xsZWdlQGdtYWlsLmNvbSIsICJ1c2VyX2lkIjogIjJkMTY3ODIxYzg1YTQzNmQ4YjNjNGU4YWIwNjA3ODFhIiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIlZpbm9kYVZlbmFrYXRzd2FteSIsICJzaWdudXBfcXVlc3Rpb24iOiAzLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4NDc4ODMxNywgImV4cGlyeV90aW1lIjogMTc4NDc4ODMxN319qobeqGFuVePHMsQ1I8jpy9oiryOXB_j5jxhy7ri-Ba2lsJO3XfGkBWJPM-cZsebu2z2vU_27gLnk_Z21DqQD",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_547723a35a2649c2bd97e7344f7a7ef5",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_faculty_subjects(
    request: Request,
    db: Session,
):

    query = db.query(models.FacultySubjects)

    faculty_subjects_all = query.all()
    faculty_subjects_all = (
        [new_data.to_dict() for new_data in faculty_subjects_all]
        if faculty_subjects_all
        else faculty_subjects_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"faculty_subjects_all": faculty_subjects_all},
    }
    return res


async def get_faculty_subjects_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FacultySubjects)
    query = query.filter(and_(models.FacultySubjects.id == id))

    faculty_subjects_one = query.first()

    faculty_subjects_one = (
        (
            faculty_subjects_one.to_dict()
            if hasattr(faculty_subjects_one, "to_dict")
            else vars(faculty_subjects_one)
        )
        if faculty_subjects_one
        else faculty_subjects_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"faculty_subjects_one": faculty_subjects_one},
    }
    return res


async def get_sections(
    request: Request,
    db: Session,
):

    query = db.query(models.Sections)

    sections_all = query.all()
    sections_all = (
        [new_data.to_dict() for new_data in sections_all]
        if sections_all
        else sections_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sections_all": sections_all},
    }
    return res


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


async def get_sections_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Sections)
    query = query.filter(and_(models.Sections.id == id))

    sections_one = query.first()

    sections_one = (
        (
            sections_one.to_dict()
            if hasattr(sections_one, "to_dict")
            else vars(sections_one)
        )
        if sections_one
        else sections_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sections_one": sections_one},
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


async def post_sections(
    request: Request,
    db: Session,
    raw_data: schemas.PostSections,
):
    name: str = raw_data.name
    course_id: Union[int, float] = raw_data.course_id
    semester_id: Union[int, float] = raw_data.semester_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "course_id": course_id,
        "semester_id": semester_id,
        "created_at_dt": created_at_dt,
    }
    new_sections = models.Sections(**record_to_be_added)
    db.add(new_sections)
    db.commit()
    db.refresh(new_sections)
    sections_inserted_record = new_sections.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sections_inserted_record": sections_inserted_record},
    }
    return res


async def get_attendance(
    request: Request,
    db: Session,
):

    query = db.query(models.Attendance)

    attendance_all = query.all()
    attendance_all = (
        [new_data.to_dict() for new_data in attendance_all]
        if attendance_all
        else attendance_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"attendance_all": attendance_all},
    }
    return res


async def get_departments(
    request: Request,
    db: Session,
):

    query = db.query(models.Departments)

    departments_all = query.all()
    departments_all = (
        [new_data.to_dict() for new_data in departments_all]
        if departments_all
        else departments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"departments_all": departments_all},
    }
    return res


async def get_audit_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.AuditLogs)

    audit_logs_all = query.all()
    audit_logs_all = (
        [new_data.to_dict() for new_data in audit_logs_all]
        if audit_logs_all
        else audit_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_all": audit_logs_all},
    }
    return res


async def get_subjects(
    request: Request,
    db: Session,
):

    query = db.query(models.Subjects)

    subjects_all = query.all()
    subjects_all = (
        [new_data.to_dict() for new_data in subjects_all]
        if subjects_all
        else subjects_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subjects_all": subjects_all},
    }
    return res


async def get_leave_requests(
    request: Request,
    db: Session,
):

    query = db.query(models.LeaveRequests)

    leave_requests_all = query.all()
    leave_requests_all = (
        [new_data.to_dict() for new_data in leave_requests_all]
        if leave_requests_all
        else leave_requests_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_requests_all": leave_requests_all},
    }
    return res


async def get_academic_years(
    request: Request,
    db: Session,
):

    query = db.query(models.AcademicYears)

    academic_years_all = query.all()
    academic_years_all = (
        [new_data.to_dict() for new_data in academic_years_all]
        if academic_years_all
        else academic_years_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"academic_years_all": academic_years_all},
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


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """6up7YcoMEwXaCiNv3TJQPJ90ZhZKmU2fRYh6Zgdez78="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def put_sections_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSectionsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    course_id: Union[int, float] = raw_data.course_id
    semester_id: Union[int, float] = raw_data.semester_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Sections)
    query = query.filter(and_(models.Sections.id == id))
    sections_edited_record = query.first()

    if sections_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "course_id": course_id,
            "semester_id": semester_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(sections_edited_record, key, value)

        db.commit()

        db.refresh(sections_edited_record)

        sections_edited_record = (
            sections_edited_record.to_dict()
            if hasattr(sections_edited_record, "to_dict")
            else vars(sections_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sections_edited_record": sections_edited_record},
    }
    return res


async def delete_sections_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Sections)
    query = query.filter(and_(models.Sections.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        sections_deleted = record_to_delete.to_dict()
    else:
        sections_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sections_deleted": sections_deleted},
    }
    return res


async def get_subjects_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Subjects)
    query = query.filter(and_(models.Subjects.id == id))

    subjects_one = query.first()

    subjects_one = (
        (
            subjects_one.to_dict()
            if hasattr(subjects_one, "to_dict")
            else vars(subjects_one)
        )
        if subjects_one
        else subjects_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subjects_one": subjects_one},
    }
    return res


async def post_subjects(
    request: Request,
    db: Session,
    raw_data: schemas.PostSubjects,
):
    name: str = raw_data.name
    code: str = raw_data.code
    course_id: Union[int, float] = raw_data.course_id
    semester_id: Union[int, float] = raw_data.semester_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "code": code,
        "name": name,
        "course_id": course_id,
        "semester_id": semester_id,
        "created_at_dt": created_at_dt,
    }
    new_subjects = models.Subjects(**record_to_be_added)
    db.add(new_subjects)
    db.commit()
    db.refresh(new_subjects)
    subjects_inserted_record = new_subjects.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subjects_inserted_record": subjects_inserted_record},
    }
    return res


async def put_subjects_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSubjectsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    code: str = raw_data.code
    course_id: Union[int, float] = raw_data.course_id
    semester_id: Union[int, float] = raw_data.semester_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Subjects)
    query = query.filter(and_(models.Subjects.id == id))
    subjects_edited_record = query.first()

    if subjects_edited_record:
        for key, value in {
            "id": id,
            "code": code,
            "name": name,
            "course_id": course_id,
            "semester_id": semester_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(subjects_edited_record, key, value)

        db.commit()

        db.refresh(subjects_edited_record)

        subjects_edited_record = (
            subjects_edited_record.to_dict()
            if hasattr(subjects_edited_record, "to_dict")
            else vars(subjects_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subjects_edited_record": subjects_edited_record},
    }
    return res


async def delete_subjects_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Subjects)
    query = query.filter(and_(models.Subjects.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        subjects_deleted = record_to_delete.to_dict()
    else:
        subjects_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subjects_deleted": subjects_deleted},
    }
    return res


async def get_departments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Departments)
    query = query.filter(and_(models.Departments.id == id))

    departments_one = query.first()

    departments_one = (
        (
            departments_one.to_dict()
            if hasattr(departments_one, "to_dict")
            else vars(departments_one)
        )
        if departments_one
        else departments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"departments_one": departments_one},
    }
    return res


async def post_departments(
    request: Request,
    db: Session,
    raw_data: schemas.PostDepartments,
):
    name: str = raw_data.name
    code: str = raw_data.code
    hod_id: Union[int, float] = raw_data.hod_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "code": code,
        "name": name,
        "hod_id": hod_id,
        "created_at_dt": created_at_dt,
    }
    new_departments = models.Departments(**record_to_be_added)
    db.add(new_departments)
    db.commit()
    db.refresh(new_departments)
    departments_inserted_record = new_departments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"departments_inserted_record": departments_inserted_record},
    }
    return res


async def put_departments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDepartmentsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    code: str = raw_data.code
    hod_id: Union[int, float] = raw_data.hod_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Departments)
    query = query.filter(and_(models.Departments.id == id))
    departments_edited_record = query.first()

    if departments_edited_record:
        for key, value in {
            "id": id,
            "code": code,
            "name": name,
            "hod_id": hod_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(departments_edited_record, key, value)

        db.commit()

        db.refresh(departments_edited_record)

        departments_edited_record = (
            departments_edited_record.to_dict()
            if hasattr(departments_edited_record, "to_dict")
            else vars(departments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"departments_edited_record": departments_edited_record},
    }
    return res


async def delete_departments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Departments)
    query = query.filter(and_(models.Departments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        departments_deleted = record_to_delete.to_dict()
    else:
        departments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"departments_deleted": departments_deleted},
    }
    return res


async def get_students_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Students)
    query = query.filter(and_(models.Students.id == id))

    students_one = query.first()

    students_one = (
        (
            students_one.to_dict()
            if hasattr(students_one, "to_dict")
            else vars(students_one)
        )
        if students_one
        else students_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"students_one": students_one},
    }
    return res


async def post_students(
    request: Request,
    db: Session,
    raw_data: schemas.PostStudents,
):
    user_id: Union[int, float] = raw_data.user_id
    hall_ticket_no: str = raw_data.hall_ticket_no
    admission_no: str = raw_data.admission_no
    name: str = raw_data.name
    photo_url: str = raw_data.photo_url
    mobile: str = raw_data.mobile
    parent_mobile: str = raw_data.parent_mobile
    whatsapp_number: str = raw_data.whatsapp_number
    aadhaar_number: str = raw_data.aadhaar_number
    abc_id: str = raw_data.abc_id
    course_id: Union[int, float] = raw_data.course_id
    semester_id: Union[int, float] = raw_data.semester_id
    section_id: Union[int, float] = raw_data.section_id
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "abc_id": abc_id,
        "mobile": mobile,
        "status": status,
        "user_id": user_id,
        "course_id": course_id,
        "photo_url": photo_url,
        "section_id": section_id,
        "semester_id": semester_id,
        "admission_no": admission_no,
        "created_at_dt": created_at_dt,
        "parent_mobile": parent_mobile,
        "updated_at_dt": updated_at_dt,
        "aadhaar_number": aadhaar_number,
        "hall_ticket_no": hall_ticket_no,
        "whatsapp_number": whatsapp_number,
    }
    new_students = models.Students(**record_to_be_added)
    db.add(new_students)
    db.commit()
    db.refresh(new_students)
    students_inserted_record = new_students.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"students_inserted_record": students_inserted_record},
    }
    return res


async def put_students_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStudentsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    hall_ticket_no: str = raw_data.hall_ticket_no
    admission_no: str = raw_data.admission_no
    name: str = raw_data.name
    photo_url: str = raw_data.photo_url
    mobile: str = raw_data.mobile
    parent_mobile: str = raw_data.parent_mobile
    whatsapp_number: str = raw_data.whatsapp_number
    aadhaar_number: str = raw_data.aadhaar_number
    abc_id: str = raw_data.abc_id
    course_id: Union[int, float] = raw_data.course_id
    semester_id: Union[int, float] = raw_data.semester_id
    section_id: Union[int, float] = raw_data.section_id
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Students)
    query = query.filter(and_(models.Students.id == id))
    students_edited_record = query.first()

    if students_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "abc_id": abc_id,
            "mobile": mobile,
            "status": status,
            "user_id": user_id,
            "course_id": course_id,
            "photo_url": photo_url,
            "section_id": section_id,
            "semester_id": semester_id,
            "admission_no": admission_no,
            "created_at_dt": created_at_dt,
            "parent_mobile": parent_mobile,
            "updated_at_dt": updated_at_dt,
            "aadhaar_number": aadhaar_number,
            "hall_ticket_no": hall_ticket_no,
            "whatsapp_number": whatsapp_number,
        }.items():
            setattr(students_edited_record, key, value)

        db.commit()

        db.refresh(students_edited_record)

        students_edited_record = (
            students_edited_record.to_dict()
            if hasattr(students_edited_record, "to_dict")
            else vars(students_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"students_edited_record": students_edited_record},
    }
    return res


async def delete_students_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Students)
    query = query.filter(and_(models.Students.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        students_deleted = record_to_delete.to_dict()
    else:
        students_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"students_deleted": students_deleted},
    }
    return res


async def get_timetables_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Timetables)
    query = query.filter(and_(models.Timetables.id == id))

    timetables_one = query.first()

    timetables_one = (
        (
            timetables_one.to_dict()
            if hasattr(timetables_one, "to_dict")
            else vars(timetables_one)
        )
        if timetables_one
        else timetables_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"timetables_one": timetables_one},
    }
    return res


async def post_timetables(
    request: Request,
    db: Session,
    raw_data: schemas.PostTimetables,
):
    section_id: Union[int, float] = raw_data.section_id
    faculty_id: Union[int, float] = raw_data.faculty_id
    subject_id: Union[int, float] = raw_data.subject_id
    day_of_week: Union[int, float] = raw_data.day_of_week
    period_start: str = raw_data.period_start
    period_end: str = raw_data.period_end
    room_number: str = raw_data.room_number
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "faculty_id": faculty_id,
        "period_end": period_end,
        "section_id": section_id,
        "subject_id": subject_id,
        "day_of_week": day_of_week,
        "room_number": room_number,
        "period_start": period_start,
        "created_at_dt": created_at_dt,
    }
    new_timetables = models.Timetables(**record_to_be_added)
    db.add(new_timetables)
    db.commit()
    db.refresh(new_timetables)
    timetables_inserted_record = new_timetables.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"timetables_inserted_record": timetables_inserted_record},
    }
    return res


async def put_timetables_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTimetablesId,
):
    id: str = raw_data.id
    section_id: Union[int, float] = raw_data.section_id
    faculty_id: Union[int, float] = raw_data.faculty_id
    subject_id: Union[int, float] = raw_data.subject_id
    day_of_week: Union[int, float] = raw_data.day_of_week
    period_start: str = raw_data.period_start
    period_end: str = raw_data.period_end
    room_number: str = raw_data.room_number
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Timetables)
    query = query.filter(and_(models.Timetables.id == id))
    timetables_edited_record = query.first()

    if timetables_edited_record:
        for key, value in {
            "id": id,
            "faculty_id": faculty_id,
            "period_end": period_end,
            "section_id": section_id,
            "subject_id": subject_id,
            "day_of_week": day_of_week,
            "room_number": room_number,
            "period_start": period_start,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(timetables_edited_record, key, value)

        db.commit()

        db.refresh(timetables_edited_record)

        timetables_edited_record = (
            timetables_edited_record.to_dict()
            if hasattr(timetables_edited_record, "to_dict")
            else vars(timetables_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"timetables_edited_record": timetables_edited_record},
    }
    return res


async def delete_timetables_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Timetables)
    query = query.filter(and_(models.Timetables.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        timetables_deleted = record_to_delete.to_dict()
    else:
        timetables_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"timetables_deleted": timetables_deleted},
    }
    return res


async def get_audit_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AuditLogs)
    query = query.filter(and_(models.AuditLogs.id == id))

    audit_logs_one = query.first()

    audit_logs_one = (
        (
            audit_logs_one.to_dict()
            if hasattr(audit_logs_one, "to_dict")
            else vars(audit_logs_one)
        )
        if audit_logs_one
        else audit_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_one": audit_logs_one},
    }
    return res


async def post_audit_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostAuditLogs,
):
    user_id: Union[int, float] = raw_data.user_id
    action: str = raw_data.action
    entity_type: str = raw_data.entity_type
    entity_id: Union[int, float] = raw_data.entity_id
    changes: str = raw_data.changes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "action": action,
        "changes": changes,
        "user_id": user_id,
        "entity_id": entity_id,
        "entity_type": entity_type,
        "created_at_dt": created_at_dt,
    }
    new_audit_logs = models.AuditLogs(**record_to_be_added)
    db.add(new_audit_logs)
    db.commit()
    db.refresh(new_audit_logs)
    audit_logs_inserted_record = new_audit_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_inserted_record": audit_logs_inserted_record},
    }
    return res


async def put_audit_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAuditLogsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    action: str = raw_data.action
    entity_type: str = raw_data.entity_type
    entity_id: Union[int, float] = raw_data.entity_id
    changes: str = raw_data.changes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.AuditLogs)
    query = query.filter(and_(models.AuditLogs.id == id))
    audit_logs_edited_record = query.first()

    if audit_logs_edited_record:
        for key, value in {
            "id": id,
            "action": action,
            "changes": changes,
            "user_id": user_id,
            "entity_id": entity_id,
            "entity_type": entity_type,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(audit_logs_edited_record, key, value)

        db.commit()

        db.refresh(audit_logs_edited_record)

        audit_logs_edited_record = (
            audit_logs_edited_record.to_dict()
            if hasattr(audit_logs_edited_record, "to_dict")
            else vars(audit_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_edited_record": audit_logs_edited_record},
    }
    return res


async def delete_audit_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AuditLogs)
    query = query.filter(and_(models.AuditLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        audit_logs_deleted = record_to_delete.to_dict()
    else:
        audit_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"audit_logs_deleted": audit_logs_deleted},
    }
    return res


async def get_attendance_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Attendance)
    query = query.filter(and_(models.Attendance.id == id))

    attendance_one = query.first()

    attendance_one = (
        (
            attendance_one.to_dict()
            if hasattr(attendance_one, "to_dict")
            else vars(attendance_one)
        )
        if attendance_one
        else attendance_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"attendance_one": attendance_one},
    }
    return res


async def post_attendance(
    request: Request,
    db: Session,
    raw_data: schemas.PostAttendance,
):
    student_id: Union[int, float] = raw_data.student_id
    faculty_id: Union[int, float] = raw_data.faculty_id
    subject_id: Union[int, float] = raw_data.subject_id
    section_id: Union[int, float] = raw_data.section_id
    attendance_date_dt: str = convert_to_datetime(raw_data.attendance_date_dt)
    period_number: Union[int, float] = raw_data.period_number
    status: str = raw_data.status
    marked_by_user_id: Union[int, float] = raw_data.marked_by_user_id
    edited_by_user_id: Union[int, float] = raw_data.edited_by_user_id
    edit_reason: str = raw_data.edit_reason
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "faculty_id": faculty_id,
        "section_id": section_id,
        "student_id": student_id,
        "subject_id": subject_id,
        "edit_reason": edit_reason,
        "created_at_dt": created_at_dt,
        "period_number": period_number,
        "updated_at_dt": updated_at_dt,
        "edited_by_user_id": edited_by_user_id,
        "marked_by_user_id": marked_by_user_id,
        "attendance_date_dt": attendance_date_dt,
    }
    new_attendance = models.Attendance(**record_to_be_added)
    db.add(new_attendance)
    db.commit()
    db.refresh(new_attendance)
    attendance_inserted_record = new_attendance.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"attendance_inserted_record": attendance_inserted_record},
    }
    return res


async def put_attendance_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAttendanceId,
):
    id: str = raw_data.id
    student_id: Union[int, float] = raw_data.student_id
    faculty_id: Union[int, float] = raw_data.faculty_id
    subject_id: Union[int, float] = raw_data.subject_id
    section_id: Union[int, float] = raw_data.section_id
    attendance_date_dt: str = convert_to_datetime(raw_data.attendance_date_dt)
    period_number: Union[int, float] = raw_data.period_number
    status: str = raw_data.status
    marked_by_user_id: Union[int, float] = raw_data.marked_by_user_id
    edited_by_user_id: Union[int, float] = raw_data.edited_by_user_id
    edit_reason: str = raw_data.edit_reason
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Attendance)
    query = query.filter(and_(models.Attendance.id == id))
    attendance_edited_record = query.first()

    if attendance_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "faculty_id": faculty_id,
            "section_id": section_id,
            "student_id": student_id,
            "subject_id": subject_id,
            "edit_reason": edit_reason,
            "created_at_dt": created_at_dt,
            "period_number": period_number,
            "updated_at_dt": updated_at_dt,
            "edited_by_user_id": edited_by_user_id,
            "marked_by_user_id": marked_by_user_id,
            "attendance_date_dt": attendance_date_dt,
        }.items():
            setattr(attendance_edited_record, key, value)

        db.commit()

        db.refresh(attendance_edited_record)

        attendance_edited_record = (
            attendance_edited_record.to_dict()
            if hasattr(attendance_edited_record, "to_dict")
            else vars(attendance_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"attendance_edited_record": attendance_edited_record},
    }
    return res


async def delete_attendance_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Attendance)
    query = query.filter(and_(models.Attendance.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        attendance_deleted = record_to_delete.to_dict()
    else:
        attendance_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"attendance_deleted": attendance_deleted},
    }
    return res


async def get_leave_requests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeaveRequests)
    query = query.filter(and_(models.LeaveRequests.id == id))

    leave_requests_one = query.first()

    leave_requests_one = (
        (
            leave_requests_one.to_dict()
            if hasattr(leave_requests_one, "to_dict")
            else vars(leave_requests_one)
        )
        if leave_requests_one
        else leave_requests_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_requests_one": leave_requests_one},
    }
    return res


async def post_leave_requests(
    request: Request,
    db: Session,
    raw_data: schemas.PostLeaveRequests,
):
    student_id: Union[int, float] = raw_data.student_id
    from_date_dt: str = convert_to_datetime(raw_data.from_date_dt)
    to_date_dt: str = convert_to_datetime(raw_data.to_date_dt)
    reason: str = raw_data.reason
    status: str = raw_data.status
    current_stage: str = raw_data.current_stage
    class_teacher_id: Union[int, float] = raw_data.class_teacher_id
    class_teacher_action: str = raw_data.class_teacher_action
    class_teacher_comment: str = raw_data.class_teacher_comment
    class_teacher_action_dt: str = convert_to_datetime(raw_data.class_teacher_action_dt)
    hod_id: Union[int, float] = raw_data.hod_id
    hod_action: str = raw_data.hod_action
    hod_comment: str = raw_data.hod_comment
    hod_action_dt: str = convert_to_datetime(raw_data.hod_action_dt)
    principal_id: Union[int, float] = raw_data.principal_id
    principal_action: str = raw_data.principal_action
    principal_comment: str = raw_data.principal_comment
    principal_action_dt: str = convert_to_datetime(raw_data.principal_action_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "hod_id": hod_id,
        "reason": reason,
        "status": status,
        "hod_action": hod_action,
        "student_id": student_id,
        "to_date_dt": to_date_dt,
        "hod_comment": hod_comment,
        "from_date_dt": from_date_dt,
        "principal_id": principal_id,
        "created_at_dt": created_at_dt,
        "current_stage": current_stage,
        "hod_action_dt": hod_action_dt,
        "updated_at_dt": updated_at_dt,
        "class_teacher_id": class_teacher_id,
        "principal_action": principal_action,
        "principal_comment": principal_comment,
        "principal_action_dt": principal_action_dt,
        "class_teacher_action": class_teacher_action,
        "class_teacher_comment": class_teacher_comment,
        "class_teacher_action_dt": class_teacher_action_dt,
    }
    new_leave_requests = models.LeaveRequests(**record_to_be_added)
    db.add(new_leave_requests)
    db.commit()
    db.refresh(new_leave_requests)
    leave_requests_inserted_record = new_leave_requests.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_requests_inserted_record": leave_requests_inserted_record},
    }
    return res


async def put_leave_requests_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLeaveRequestsId,
):
    id: str = raw_data.id
    student_id: Union[int, float] = raw_data.student_id
    from_date_dt: str = convert_to_datetime(raw_data.from_date_dt)
    to_date_dt: str = convert_to_datetime(raw_data.to_date_dt)
    reason: str = raw_data.reason
    status: str = raw_data.status
    current_stage: str = raw_data.current_stage
    class_teacher_id: Union[int, float] = raw_data.class_teacher_id
    class_teacher_action: str = raw_data.class_teacher_action
    class_teacher_comment: str = raw_data.class_teacher_comment
    class_teacher_action_dt: str = convert_to_datetime(raw_data.class_teacher_action_dt)
    hod_id: Union[int, float] = raw_data.hod_id
    hod_action: str = raw_data.hod_action
    hod_comment: str = raw_data.hod_comment
    hod_action_dt: str = convert_to_datetime(raw_data.hod_action_dt)
    principal_id: Union[int, float] = raw_data.principal_id
    principal_action: str = raw_data.principal_action
    principal_comment: str = raw_data.principal_comment
    principal_action_dt: str = convert_to_datetime(raw_data.principal_action_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.LeaveRequests)
    query = query.filter(and_(models.LeaveRequests.id == id))
    leave_requests_edited_record = query.first()

    if leave_requests_edited_record:
        for key, value in {
            "id": id,
            "hod_id": hod_id,
            "reason": reason,
            "status": status,
            "hod_action": hod_action,
            "student_id": student_id,
            "to_date_dt": to_date_dt,
            "hod_comment": hod_comment,
            "from_date_dt": from_date_dt,
            "principal_id": principal_id,
            "created_at_dt": created_at_dt,
            "current_stage": current_stage,
            "hod_action_dt": hod_action_dt,
            "updated_at_dt": updated_at_dt,
            "class_teacher_id": class_teacher_id,
            "principal_action": principal_action,
            "principal_comment": principal_comment,
            "principal_action_dt": principal_action_dt,
            "class_teacher_action": class_teacher_action,
            "class_teacher_comment": class_teacher_comment,
            "class_teacher_action_dt": class_teacher_action_dt,
        }.items():
            setattr(leave_requests_edited_record, key, value)

        db.commit()

        db.refresh(leave_requests_edited_record)

        leave_requests_edited_record = (
            leave_requests_edited_record.to_dict()
            if hasattr(leave_requests_edited_record, "to_dict")
            else vars(leave_requests_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_requests_edited_record": leave_requests_edited_record},
    }
    return res


async def delete_leave_requests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeaveRequests)
    query = query.filter(and_(models.LeaveRequests.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        leave_requests_deleted = record_to_delete.to_dict()
    else:
        leave_requests_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leave_requests_deleted": leave_requests_deleted},
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
    }
    return res


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    role: str = raw_data.role
    full_name: str = raw_data.full_name
    mobile: str = raw_data.mobile
    profile_image_url: str = raw_data.profile_image_url
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "role": role,
        "mobile": mobile,
        "user_id": user_id,
        "full_name": full_name,
        "is_active": is_active,
        "created_at_dt": created_at_dt,
        "profile_image_url": profile_image_url,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
    }
    return res


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    role: str = raw_data.role
    full_name: str = raw_data.full_name
    mobile: str = raw_data.mobile
    profile_image_url: str = raw_data.profile_image_url
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "mobile": mobile,
            "user_id": user_id,
            "full_name": full_name,
            "is_active": is_active,
            "created_at_dt": created_at_dt,
            "profile_image_url": profile_image_url,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
    }
    return res


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
    }
    return res


async def put_holidays_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutHolidaysId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    holiday_date_dt: str = convert_to_datetime(raw_data.holiday_date_dt)
    scope: str = raw_data.scope
    department_id: Union[int, float] = raw_data.department_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Holidays)
    query = query.filter(and_(models.Holidays.id == id))
    holidays_edited_record = query.first()

    if holidays_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "scope": scope,
            "created_at_dt": created_at_dt,
            "department_id": department_id,
            "holiday_date_dt": holiday_date_dt,
        }.items():
            setattr(holidays_edited_record, key, value)

        db.commit()

        db.refresh(holidays_edited_record)

        holidays_edited_record = (
            holidays_edited_record.to_dict()
            if hasattr(holidays_edited_record, "to_dict")
            else vars(holidays_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"holidays_edited_record": holidays_edited_record},
    }
    return res


async def delete_holidays_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Holidays)
    query = query.filter(and_(models.Holidays.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        holidays_deleted = record_to_delete.to_dict()
    else:
        holidays_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"holidays_deleted": holidays_deleted},
    }
    return res


async def get_academic_years_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AcademicYears)
    query = query.filter(and_(models.AcademicYears.id == id))

    academic_years_one = query.first()

    academic_years_one = (
        (
            academic_years_one.to_dict()
            if hasattr(academic_years_one, "to_dict")
            else vars(academic_years_one)
        )
        if academic_years_one
        else academic_years_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"academic_years_one": academic_years_one},
    }
    return res


async def post_academic_years(
    request: Request,
    db: Session,
    raw_data: schemas.PostAcademicYears,
):
    name: str = raw_data.name
    start_date_dt: str = convert_to_datetime(raw_data.start_date_dt)
    end_date_dt: str = convert_to_datetime(raw_data.end_date_dt)
    is_current: Union[int, float] = raw_data.is_current
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "is_current": is_current,
        "end_date_dt": end_date_dt,
        "created_at_dt": created_at_dt,
        "start_date_dt": start_date_dt,
    }
    new_academic_years = models.AcademicYears(**record_to_be_added)
    db.add(new_academic_years)
    db.commit()
    db.refresh(new_academic_years)
    academic_years_inserted_record = new_academic_years.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"academic_years_inserted_record": academic_years_inserted_record},
    }
    return res


async def put_academic_years_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAcademicYearsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    start_date_dt: str = convert_to_datetime(raw_data.start_date_dt)
    end_date_dt: str = convert_to_datetime(raw_data.end_date_dt)
    is_current: Union[int, float] = raw_data.is_current
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.AcademicYears)
    query = query.filter(and_(models.AcademicYears.id == id))
    academic_years_edited_record = query.first()

    if academic_years_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "is_current": is_current,
            "end_date_dt": end_date_dt,
            "created_at_dt": created_at_dt,
            "start_date_dt": start_date_dt,
        }.items():
            setattr(academic_years_edited_record, key, value)

        db.commit()

        db.refresh(academic_years_edited_record)

        academic_years_edited_record = (
            academic_years_edited_record.to_dict()
            if hasattr(academic_years_edited_record, "to_dict")
            else vars(academic_years_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"academic_years_edited_record": academic_years_edited_record},
    }
    return res


async def delete_academic_years_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AcademicYears)
    query = query.filter(and_(models.AcademicYears.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        academic_years_deleted = record_to_delete.to_dict()
    else:
        academic_years_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"academic_years_deleted": academic_years_deleted},
    }
    return res


async def get_courses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Courses)
    query = query.filter(and_(models.Courses.id == id))

    courses_one = query.first()

    courses_one = (
        (
            courses_one.to_dict()
            if hasattr(courses_one, "to_dict")
            else vars(courses_one)
        )
        if courses_one
        else courses_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"courses_one": courses_one},
    }
    return res


async def post_courses(
    request: Request,
    db: Session,
    raw_data: schemas.PostCourses,
):
    name: str = raw_data.name
    code: str = raw_data.code
    duration_years: Union[int, float] = raw_data.duration_years
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "code": code,
        "name": name,
        "created_at_dt": created_at_dt,
        "duration_years": duration_years,
    }
    new_courses = models.Courses(**record_to_be_added)
    db.add(new_courses)
    db.commit()
    db.refresh(new_courses)
    courses_inserted_record = new_courses.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"courses_inserted_record": courses_inserted_record},
    }
    return res


async def put_courses_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCoursesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    code: str = raw_data.code
    duration_years: Union[int, float] = raw_data.duration_years
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Courses)
    query = query.filter(and_(models.Courses.id == id))
    courses_edited_record = query.first()

    if courses_edited_record:
        for key, value in {
            "id": id,
            "code": code,
            "name": name,
            "created_at_dt": created_at_dt,
            "duration_years": duration_years,
        }.items():
            setattr(courses_edited_record, key, value)

        db.commit()

        db.refresh(courses_edited_record)

        courses_edited_record = (
            courses_edited_record.to_dict()
            if hasattr(courses_edited_record, "to_dict")
            else vars(courses_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"courses_edited_record": courses_edited_record},
    }
    return res


async def delete_courses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Courses)
    query = query.filter(and_(models.Courses.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        courses_deleted = record_to_delete.to_dict()
    else:
        courses_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"courses_deleted": courses_deleted},
    }
    return res


async def put_semesters_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSemestersId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    academic_year_id: Union[int, float] = raw_data.academic_year_id
    start_date_dt: str = convert_to_datetime(raw_data.start_date_dt)
    end_date_dt: str = convert_to_datetime(raw_data.end_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Semesters)
    query = query.filter(and_(models.Semesters.id == id))
    semesters_edited_record = query.first()

    if semesters_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "end_date_dt": end_date_dt,
            "created_at_dt": created_at_dt,
            "start_date_dt": start_date_dt,
            "academic_year_id": academic_year_id,
        }.items():
            setattr(semesters_edited_record, key, value)

        db.commit()

        db.refresh(semesters_edited_record)

        semesters_edited_record = (
            semesters_edited_record.to_dict()
            if hasattr(semesters_edited_record, "to_dict")
            else vars(semesters_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"semesters_edited_record": semesters_edited_record},
    }
    return res


async def delete_semesters_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Semesters)
    query = query.filter(and_(models.Semesters.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        semesters_deleted = record_to_delete.to_dict()
    else:
        semesters_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"semesters_deleted": semesters_deleted},
    }
    return res


async def get_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    notifications_one = query.first()

    notifications_one = (
        (
            notifications_one.to_dict()
            if hasattr(notifications_one, "to_dict")
            else vars(notifications_one)
        )
        if notifications_one
        else notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_one": notifications_one},
    }
    return res


async def post_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotifications,
):
    recipient_user_id: Union[int, float] = raw_data.recipient_user_id
    type: str = raw_data.type
    title: str = raw_data.title
    message: str = raw_data.message
    is_read: Union[int, float] = raw_data.is_read
    sent_via_email: Union[int, float] = raw_data.sent_via_email
    sent_via_sms: Union[int, float] = raw_data.sent_via_sms
    sent_via_whatsapp: Union[int, float] = raw_data.sent_via_whatsapp
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "type": type,
        "title": title,
        "is_read": is_read,
        "message": message,
        "sent_via_sms": sent_via_sms,
        "created_at_dt": created_at_dt,
        "sent_via_email": sent_via_email,
        "recipient_user_id": recipient_user_id,
        "sent_via_whatsapp": sent_via_whatsapp,
    }
    new_notifications = models.Notifications(**record_to_be_added)
    db.add(new_notifications)
    db.commit()
    db.refresh(new_notifications)
    notifications_inserted_record = new_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_inserted_record": notifications_inserted_record},
    }
    return res


async def put_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationsId,
):
    id: str = raw_data.id
    recipient_user_id: Union[int, float] = raw_data.recipient_user_id
    type: str = raw_data.type
    title: str = raw_data.title
    message: str = raw_data.message
    is_read: Union[int, float] = raw_data.is_read
    sent_via_email: Union[int, float] = raw_data.sent_via_email
    sent_via_sms: Union[int, float] = raw_data.sent_via_sms
    sent_via_whatsapp: Union[int, float] = raw_data.sent_via_whatsapp
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))
    notifications_edited_record = query.first()

    if notifications_edited_record:
        for key, value in {
            "id": id,
            "type": type,
            "title": title,
            "is_read": is_read,
            "message": message,
            "sent_via_sms": sent_via_sms,
            "created_at_dt": created_at_dt,
            "sent_via_email": sent_via_email,
            "recipient_user_id": recipient_user_id,
            "sent_via_whatsapp": sent_via_whatsapp,
        }.items():
            setattr(notifications_edited_record, key, value)

        db.commit()

        db.refresh(notifications_edited_record)

        notifications_edited_record = (
            notifications_edited_record.to_dict()
            if hasattr(notifications_edited_record, "to_dict")
            else vars(notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_edited_record": notifications_edited_record},
    }
    return res


async def delete_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notifications_deleted = record_to_delete.to_dict()
    else:
        notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_deleted": notifications_deleted},
    }
    return res


async def get_faculty_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Faculty)
    query = query.filter(and_(models.Faculty.id == id))

    faculty_one = query.first()

    faculty_one = (
        (
            faculty_one.to_dict()
            if hasattr(faculty_one, "to_dict")
            else vars(faculty_one)
        )
        if faculty_one
        else faculty_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"faculty_one": faculty_one},
    }
    return res


async def post_faculty(
    request: Request,
    db: Session,
    raw_data: schemas.PostFaculty,
):
    user_id: Union[int, float] = raw_data.user_id
    employee_id: str = raw_data.employee_id
    name: str = raw_data.name
    department_id: Union[int, float] = raw_data.department_id
    workload_hours: Union[int, float] = raw_data.workload_hours
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "user_id": user_id,
        "is_active": is_active,
        "employee_id": employee_id,
        "created_at_dt": created_at_dt,
        "department_id": department_id,
        "updated_at_dt": updated_at_dt,
        "workload_hours": workload_hours,
    }
    new_faculty = models.Faculty(**record_to_be_added)
    db.add(new_faculty)
    db.commit()
    db.refresh(new_faculty)
    faculty_inserted_record = new_faculty.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"faculty_inserted_record": faculty_inserted_record},
    }
    return res


async def put_faculty_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFacultyId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    employee_id: str = raw_data.employee_id
    name: str = raw_data.name
    department_id: Union[int, float] = raw_data.department_id
    workload_hours: Union[int, float] = raw_data.workload_hours
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Faculty)
    query = query.filter(and_(models.Faculty.id == id))
    faculty_edited_record = query.first()

    if faculty_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "user_id": user_id,
            "is_active": is_active,
            "employee_id": employee_id,
            "created_at_dt": created_at_dt,
            "department_id": department_id,
            "updated_at_dt": updated_at_dt,
            "workload_hours": workload_hours,
        }.items():
            setattr(faculty_edited_record, key, value)

        db.commit()

        db.refresh(faculty_edited_record)

        faculty_edited_record = (
            faculty_edited_record.to_dict()
            if hasattr(faculty_edited_record, "to_dict")
            else vars(faculty_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"faculty_edited_record": faculty_edited_record},
    }
    return res


async def delete_faculty_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Faculty)
    query = query.filter(and_(models.Faculty.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        faculty_deleted = record_to_delete.to_dict()
    else:
        faculty_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"faculty_deleted": faculty_deleted},
    }
    return res


async def post_faculty_subjects(
    request: Request,
    db: Session,
    raw_data: schemas.PostFacultySubjects,
):
    faculty_id: Union[int, float] = raw_data.faculty_id
    subject_id: Union[int, float] = raw_data.subject_id
    assigned_at_dt: str = convert_to_datetime(raw_data.assigned_at_dt)

    record_to_be_added = {
        "faculty_id": faculty_id,
        "subject_id": subject_id,
        "assigned_at_dt": assigned_at_dt,
    }
    new_faculty_subjects = models.FacultySubjects(**record_to_be_added)
    db.add(new_faculty_subjects)
    db.commit()
    db.refresh(new_faculty_subjects)
    faculty_subjects_inserted_record = new_faculty_subjects.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"faculty_subjects_inserted_record": faculty_subjects_inserted_record},
    }
    return res


async def put_faculty_subjects_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFacultySubjectsId,
):
    id: str = raw_data.id
    faculty_id: Union[int, float] = raw_data.faculty_id
    subject_id: Union[int, float] = raw_data.subject_id
    assigned_at_dt: str = convert_to_datetime(raw_data.assigned_at_dt)

    query = db.query(models.FacultySubjects)
    query = query.filter(and_(models.FacultySubjects.id == id))
    faculty_subjects_edited_record = query.first()

    if faculty_subjects_edited_record:
        for key, value in {
            "id": id,
            "faculty_id": faculty_id,
            "subject_id": subject_id,
            "assigned_at_dt": assigned_at_dt,
        }.items():
            setattr(faculty_subjects_edited_record, key, value)

        db.commit()

        db.refresh(faculty_subjects_edited_record)

        faculty_subjects_edited_record = (
            faculty_subjects_edited_record.to_dict()
            if hasattr(faculty_subjects_edited_record, "to_dict")
            else vars(faculty_subjects_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"faculty_subjects_edited_record": faculty_subjects_edited_record},
    }
    return res


async def delete_faculty_subjects_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FacultySubjects)
    query = query.filter(and_(models.FacultySubjects.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        faculty_subjects_deleted = record_to_delete.to_dict()
    else:
        faculty_subjects_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"faculty_subjects_deleted": faculty_subjects_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """6up7YcoMEwXaCiNv3TJQPJ90ZhZKmU2fRYh6Zgdez78="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """6up7YcoMEwXaCiNv3TJQPJ90ZhZKmU2fRYh6Zgdez78=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
