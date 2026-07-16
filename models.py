from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class AcademicYears(Base):
    __tablename__ = "academic_years"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    start_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    end_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    is_current = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Attendance(Base):
    __tablename__ = "attendance"

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, nullable=True)
    faculty_id = Column(Integer, nullable=True)
    subject_id = Column(Integer, nullable=True)
    section_id = Column(Integer, nullable=True)
    attendance_date_dt = Column(DateTime, server_default=text_sql("now()"))
    period_number = Column(Integer, nullable=True)
    status = Column(String)
    marked_by_user_id = Column(Integer, nullable=True)
    edited_by_user_id = Column(Integer, nullable=True)
    edit_reason = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class AuditLogs(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    action = Column(String, nullable=True)
    entity_type = Column(String, nullable=True)
    entity_id = Column(Integer, nullable=True)
    changes = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Courses(Base):
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    code = Column(String, nullable=True)
    duration_years = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Departments(Base):
    __tablename__ = "departments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    code = Column(String, nullable=True)
    hod_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Faculty(Base):
    __tablename__ = "faculty"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    employee_id = Column(String)
    name = Column(String)
    department_id = Column(Integer, nullable=True)
    workload_hours = Column(Integer, nullable=True)
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class FacultySubjects(Base):
    __tablename__ = "faculty_subjects"

    id = Column(Integer, primary_key=True, autoincrement=True)
    faculty_id = Column(Integer, nullable=True)
    subject_id = Column(Integer, nullable=True)
    assigned_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Holidays(Base):
    __tablename__ = "holidays"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    holiday_date_dt = Column(DateTime, server_default=text_sql("now()"))
    scope = Column(String, nullable=True)
    department_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class LeaveRequests(Base):
    __tablename__ = "leave_requests"

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, nullable=True)
    from_date_dt = Column(DateTime, server_default=text_sql("now()"))
    to_date_dt = Column(DateTime, server_default=text_sql("now()"))
    reason = Column(String, nullable=True)
    status = Column(String, nullable=True)
    current_stage = Column(String, nullable=True)
    class_teacher_id = Column(Integer, nullable=True)
    class_teacher_action = Column(String, nullable=True)
    class_teacher_comment = Column(String, nullable=True)
    class_teacher_action_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    hod_id = Column(Integer, nullable=True)
    hod_action = Column(String, nullable=True)
    hod_comment = Column(String, nullable=True)
    hod_action_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    principal_id = Column(Integer, nullable=True)
    principal_action = Column(String, nullable=True)
    principal_comment = Column(String, nullable=True)
    principal_action_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Notifications(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    recipient_user_id = Column(Integer, nullable=True)
    type = Column(String, nullable=True)
    title = Column(String, nullable=True)
    message = Column(String, nullable=True)
    is_read = Column(Integer, nullable=True)
    sent_via_email = Column(Integer, nullable=True)
    sent_via_sms = Column(Integer, nullable=True)
    sent_via_whatsapp = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Sections(Base):
    __tablename__ = "sections"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    course_id = Column(Integer, nullable=True)
    semester_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Semesters(Base):
    __tablename__ = "semesters"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    academic_year_id = Column(Integer, nullable=True)
    start_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    end_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Students(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    hall_ticket_no = Column(String)
    admission_no = Column(String)
    name = Column(String)
    photo_url = Column(String, nullable=True)
    mobile = Column(String, nullable=True)
    parent_mobile = Column(String, nullable=True)
    whatsapp_number = Column(String, nullable=True)
    aadhaar_number = Column(String, nullable=True)
    abc_id = Column(String, nullable=True)
    course_id = Column(Integer, nullable=True)
    semester_id = Column(Integer, nullable=True)
    section_id = Column(Integer, nullable=True)
    status = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Subjects(Base):
    __tablename__ = "subjects"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    code = Column(String, nullable=True)
    course_id = Column(Integer, nullable=True)
    semester_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Timetables(Base):
    __tablename__ = "timetables"

    id = Column(Integer, primary_key=True, autoincrement=True)
    section_id = Column(Integer, nullable=True)
    faculty_id = Column(Integer, nullable=True)
    subject_id = Column(Integer, nullable=True)
    day_of_week = Column(Integer, nullable=True)
    period_start = Column(String, nullable=True)
    period_end = Column(String, nullable=True)
    room_number = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserProfiles(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    role = Column(String)
    full_name = Column(String, nullable=True)
    mobile = Column(String, nullable=True)
    profile_image_url = Column(String, nullable=True)
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


