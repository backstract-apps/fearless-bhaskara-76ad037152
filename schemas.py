from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AcademicYears(BaseModel):
    name: str
    start_date_dt: Optional[Any]=None
    end_date_dt: Optional[Any]=None
    is_current: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadAcademicYears(BaseModel):
    name: str
    start_date_dt: Optional[Any]=None
    end_date_dt: Optional[Any]=None
    is_current: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Attendance(BaseModel):
    student_id: Optional[Union[int, float]]=None
    faculty_id: Optional[Union[int, float]]=None
    subject_id: Optional[Union[int, float]]=None
    section_id: Optional[Union[int, float]]=None
    attendance_date_dt: Any
    period_number: Optional[Union[int, float]]=None
    status: str
    marked_by_user_id: Optional[Union[int, float]]=None
    edited_by_user_id: Optional[Union[int, float]]=None
    edit_reason: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadAttendance(BaseModel):
    student_id: Optional[Union[int, float]]=None
    faculty_id: Optional[Union[int, float]]=None
    subject_id: Optional[Union[int, float]]=None
    section_id: Optional[Union[int, float]]=None
    attendance_date_dt: Any
    period_number: Optional[Union[int, float]]=None
    status: str
    marked_by_user_id: Optional[Union[int, float]]=None
    edited_by_user_id: Optional[Union[int, float]]=None
    edit_reason: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class AuditLogs(BaseModel):
    user_id: Optional[Union[int, float]]=None
    action: Optional[str]=None
    entity_type: Optional[str]=None
    entity_id: Optional[Union[int, float]]=None
    changes: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadAuditLogs(BaseModel):
    user_id: Optional[Union[int, float]]=None
    action: Optional[str]=None
    entity_type: Optional[str]=None
    entity_id: Optional[Union[int, float]]=None
    changes: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Courses(BaseModel):
    name: str
    code: Optional[str]=None
    duration_years: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadCourses(BaseModel):
    name: str
    code: Optional[str]=None
    duration_years: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Departments(BaseModel):
    name: str
    code: Optional[str]=None
    hod_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadDepartments(BaseModel):
    name: str
    code: Optional[str]=None
    hod_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Faculty(BaseModel):
    user_id: Optional[Union[int, float]]=None
    employee_id: str
    name: str
    department_id: Optional[Union[int, float]]=None
    workload_hours: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadFaculty(BaseModel):
    user_id: Optional[Union[int, float]]=None
    employee_id: str
    name: str
    department_id: Optional[Union[int, float]]=None
    workload_hours: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class FacultySubjects(BaseModel):
    faculty_id: Optional[Union[int, float]]=None
    subject_id: Optional[Union[int, float]]=None
    assigned_at_dt: Optional[Any]=None


class ReadFacultySubjects(BaseModel):
    faculty_id: Optional[Union[int, float]]=None
    subject_id: Optional[Union[int, float]]=None
    assigned_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Holidays(BaseModel):
    name: str
    holiday_date_dt: Any
    scope: Optional[str]=None
    department_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadHolidays(BaseModel):
    name: str
    holiday_date_dt: Any
    scope: Optional[str]=None
    department_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class LeaveRequests(BaseModel):
    student_id: Optional[Union[int, float]]=None
    from_date_dt: Any
    to_date_dt: Any
    reason: Optional[str]=None
    status: Optional[str]=None
    current_stage: Optional[str]=None
    class_teacher_id: Optional[Union[int, float]]=None
    class_teacher_action: Optional[str]=None
    class_teacher_comment: Optional[str]=None
    class_teacher_action_dt: Optional[Any]=None
    hod_id: Optional[Union[int, float]]=None
    hod_action: Optional[str]=None
    hod_comment: Optional[str]=None
    hod_action_dt: Optional[Any]=None
    principal_id: Optional[Union[int, float]]=None
    principal_action: Optional[str]=None
    principal_comment: Optional[str]=None
    principal_action_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadLeaveRequests(BaseModel):
    student_id: Optional[Union[int, float]]=None
    from_date_dt: Any
    to_date_dt: Any
    reason: Optional[str]=None
    status: Optional[str]=None
    current_stage: Optional[str]=None
    class_teacher_id: Optional[Union[int, float]]=None
    class_teacher_action: Optional[str]=None
    class_teacher_comment: Optional[str]=None
    class_teacher_action_dt: Optional[Any]=None
    hod_id: Optional[Union[int, float]]=None
    hod_action: Optional[str]=None
    hod_comment: Optional[str]=None
    hod_action_dt: Optional[Any]=None
    principal_id: Optional[Union[int, float]]=None
    principal_action: Optional[str]=None
    principal_comment: Optional[str]=None
    principal_action_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Notifications(BaseModel):
    recipient_user_id: Optional[Union[int, float]]=None
    type: Optional[str]=None
    title: Optional[str]=None
    message: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    sent_via_email: Optional[Union[int, float]]=None
    sent_via_sms: Optional[Union[int, float]]=None
    sent_via_whatsapp: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadNotifications(BaseModel):
    recipient_user_id: Optional[Union[int, float]]=None
    type: Optional[str]=None
    title: Optional[str]=None
    message: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    sent_via_email: Optional[Union[int, float]]=None
    sent_via_sms: Optional[Union[int, float]]=None
    sent_via_whatsapp: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Sections(BaseModel):
    name: str
    course_id: Optional[Union[int, float]]=None
    semester_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadSections(BaseModel):
    name: str
    course_id: Optional[Union[int, float]]=None
    semester_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Semesters(BaseModel):
    name: str
    academic_year_id: Optional[Union[int, float]]=None
    start_date_dt: Optional[Any]=None
    end_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadSemesters(BaseModel):
    name: str
    academic_year_id: Optional[Union[int, float]]=None
    start_date_dt: Optional[Any]=None
    end_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Students(BaseModel):
    user_id: Optional[Union[int, float]]=None
    hall_ticket_no: str
    admission_no: str
    name: str
    photo_url: Optional[str]=None
    mobile: Optional[str]=None
    parent_mobile: Optional[str]=None
    whatsapp_number: Optional[str]=None
    aadhaar_number: Optional[str]=None
    abc_id: Optional[str]=None
    course_id: Optional[Union[int, float]]=None
    semester_id: Optional[Union[int, float]]=None
    section_id: Optional[Union[int, float]]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadStudents(BaseModel):
    user_id: Optional[Union[int, float]]=None
    hall_ticket_no: str
    admission_no: str
    name: str
    photo_url: Optional[str]=None
    mobile: Optional[str]=None
    parent_mobile: Optional[str]=None
    whatsapp_number: Optional[str]=None
    aadhaar_number: Optional[str]=None
    abc_id: Optional[str]=None
    course_id: Optional[Union[int, float]]=None
    semester_id: Optional[Union[int, float]]=None
    section_id: Optional[Union[int, float]]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Subjects(BaseModel):
    name: str
    code: Optional[str]=None
    course_id: Optional[Union[int, float]]=None
    semester_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadSubjects(BaseModel):
    name: str
    code: Optional[str]=None
    course_id: Optional[Union[int, float]]=None
    semester_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Timetables(BaseModel):
    section_id: Optional[Union[int, float]]=None
    faculty_id: Optional[Union[int, float]]=None
    subject_id: Optional[Union[int, float]]=None
    day_of_week: Optional[Union[int, float]]=None
    period_start: Optional[str]=None
    period_end: Optional[str]=None
    room_number: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadTimetables(BaseModel):
    section_id: Optional[Union[int, float]]=None
    faculty_id: Optional[Union[int, float]]=None
    subject_id: Optional[Union[int, float]]=None
    day_of_week: Optional[Union[int, float]]=None
    period_start: Optional[str]=None
    period_end: Optional[str]=None
    room_number: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    role: str
    full_name: Optional[str]=None
    mobile: Optional[str]=None
    profile_image_url: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    role: str
    full_name: Optional[str]=None
    mobile: Optional[str]=None
    profile_image_url: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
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




class PostHolidays(BaseModel):
    name: str = Field(..., max_length=100)
    holiday_date_dt: str = Field(..., max_length=100)
    scope: Optional[str]=None
    department_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSemesters(BaseModel):
    name: str = Field(..., max_length=50)
    academic_year_id: Optional[Union[int, float]]=None
    start_date_dt: Optional[str]=None
    end_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSections(BaseModel):
    name: str = Field(..., max_length=50)
    course_id: Optional[Union[int, float]]=None
    semester_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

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



class PutSectionsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=50)
    course_id: Optional[Union[int, float]]=None
    semester_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSubjects(BaseModel):
    name: str = Field(..., max_length=100)
    code: Optional[str]=None
    course_id: Optional[Union[int, float]]=None
    semester_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSubjectsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    code: Optional[str]=None
    course_id: Optional[Union[int, float]]=None
    semester_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDepartments(BaseModel):
    name: str = Field(..., max_length=100)
    code: Optional[str]=None
    hod_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDepartmentsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    code: Optional[str]=None
    hod_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStudents(BaseModel):
    user_id: Optional[Union[int, float]]=None
    hall_ticket_no: str = Field(..., max_length=50)
    admission_no: str = Field(..., max_length=50)
    name: str = Field(..., max_length=100)
    photo_url: Optional[str]=None
    mobile: Optional[str]=None
    parent_mobile: Optional[str]=None
    whatsapp_number: Optional[str]=None
    aadhaar_number: Optional[str]=None
    abc_id: Optional[str]=None
    course_id: Optional[Union[int, float]]=None
    semester_id: Optional[Union[int, float]]=None
    section_id: Optional[Union[int, float]]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStudentsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    hall_ticket_no: str = Field(..., max_length=50)
    admission_no: str = Field(..., max_length=50)
    name: str = Field(..., max_length=100)
    photo_url: Optional[str]=None
    mobile: Optional[str]=None
    parent_mobile: Optional[str]=None
    whatsapp_number: Optional[str]=None
    aadhaar_number: Optional[str]=None
    abc_id: Optional[str]=None
    course_id: Optional[Union[int, float]]=None
    semester_id: Optional[Union[int, float]]=None
    section_id: Optional[Union[int, float]]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTimetables(BaseModel):
    section_id: Optional[Union[int, float]]=None
    faculty_id: Optional[Union[int, float]]=None
    subject_id: Optional[Union[int, float]]=None
    day_of_week: Optional[Union[int, float]]=None
    period_start: Optional[str]=None
    period_end: Optional[str]=None
    room_number: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTimetablesId(BaseModel):
    id: str = Field(..., max_length=100)
    section_id: Optional[Union[int, float]]=None
    faculty_id: Optional[Union[int, float]]=None
    subject_id: Optional[Union[int, float]]=None
    day_of_week: Optional[Union[int, float]]=None
    period_start: Optional[str]=None
    period_end: Optional[str]=None
    room_number: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAuditLogs(BaseModel):
    user_id: Optional[Union[int, float]]=None
    action: Optional[str]=None
    entity_type: Optional[str]=None
    entity_id: Optional[Union[int, float]]=None
    changes: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAuditLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    action: Optional[str]=None
    entity_type: Optional[str]=None
    entity_id: Optional[Union[int, float]]=None
    changes: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAttendance(BaseModel):
    student_id: Optional[Union[int, float]]=None
    faculty_id: Optional[Union[int, float]]=None
    subject_id: Optional[Union[int, float]]=None
    section_id: Optional[Union[int, float]]=None
    attendance_date_dt: str = Field(..., max_length=100)
    period_number: Optional[Union[int, float]]=None
    status: str = Field(..., max_length=50)
    marked_by_user_id: Optional[Union[int, float]]=None
    edited_by_user_id: Optional[Union[int, float]]=None
    edit_reason: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAttendanceId(BaseModel):
    id: str = Field(..., max_length=100)
    student_id: Optional[Union[int, float]]=None
    faculty_id: Optional[Union[int, float]]=None
    subject_id: Optional[Union[int, float]]=None
    section_id: Optional[Union[int, float]]=None
    attendance_date_dt: str = Field(..., max_length=100)
    period_number: Optional[Union[int, float]]=None
    status: str = Field(..., max_length=50)
    marked_by_user_id: Optional[Union[int, float]]=None
    edited_by_user_id: Optional[Union[int, float]]=None
    edit_reason: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostLeaveRequests(BaseModel):
    student_id: Optional[Union[int, float]]=None
    from_date_dt: str = Field(..., max_length=100)
    to_date_dt: str = Field(..., max_length=100)
    reason: Optional[str]=None
    status: Optional[str]=None
    current_stage: Optional[str]=None
    class_teacher_id: Optional[Union[int, float]]=None
    class_teacher_action: Optional[str]=None
    class_teacher_comment: Optional[str]=None
    class_teacher_action_dt: Optional[str]=None
    hod_id: Optional[Union[int, float]]=None
    hod_action: Optional[str]=None
    hod_comment: Optional[str]=None
    hod_action_dt: Optional[str]=None
    principal_id: Optional[Union[int, float]]=None
    principal_action: Optional[str]=None
    principal_comment: Optional[str]=None
    principal_action_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutLeaveRequestsId(BaseModel):
    id: str = Field(..., max_length=100)
    student_id: Optional[Union[int, float]]=None
    from_date_dt: str = Field(..., max_length=100)
    to_date_dt: str = Field(..., max_length=100)
    reason: Optional[str]=None
    status: Optional[str]=None
    current_stage: Optional[str]=None
    class_teacher_id: Optional[Union[int, float]]=None
    class_teacher_action: Optional[str]=None
    class_teacher_comment: Optional[str]=None
    class_teacher_action_dt: Optional[str]=None
    hod_id: Optional[Union[int, float]]=None
    hod_action: Optional[str]=None
    hod_comment: Optional[str]=None
    hod_action_dt: Optional[str]=None
    principal_id: Optional[Union[int, float]]=None
    principal_action: Optional[str]=None
    principal_comment: Optional[str]=None
    principal_action_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    role: str = Field(..., max_length=50)
    full_name: Optional[str]=None
    mobile: Optional[str]=None
    profile_image_url: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    role: str = Field(..., max_length=50)
    full_name: Optional[str]=None
    mobile: Optional[str]=None
    profile_image_url: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutHolidaysId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    holiday_date_dt: str = Field(..., max_length=100)
    scope: Optional[str]=None
    department_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAcademicYears(BaseModel):
    name: str = Field(..., max_length=50)
    start_date_dt: Optional[str]=None
    end_date_dt: Optional[str]=None
    is_current: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAcademicYearsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=50)
    start_date_dt: Optional[str]=None
    end_date_dt: Optional[str]=None
    is_current: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCourses(BaseModel):
    name: str = Field(..., max_length=100)
    code: Optional[str]=None
    duration_years: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCoursesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    code: Optional[str]=None
    duration_years: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSemestersId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=50)
    academic_year_id: Optional[Union[int, float]]=None
    start_date_dt: Optional[str]=None
    end_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotifications(BaseModel):
    recipient_user_id: Optional[Union[int, float]]=None
    type: Optional[str]=None
    title: Optional[str]=None
    message: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    sent_via_email: Optional[Union[int, float]]=None
    sent_via_sms: Optional[Union[int, float]]=None
    sent_via_whatsapp: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    recipient_user_id: Optional[Union[int, float]]=None
    type: Optional[str]=None
    title: Optional[str]=None
    message: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    sent_via_email: Optional[Union[int, float]]=None
    sent_via_sms: Optional[Union[int, float]]=None
    sent_via_whatsapp: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFaculty(BaseModel):
    user_id: Optional[Union[int, float]]=None
    employee_id: str = Field(..., max_length=50)
    name: str = Field(..., max_length=100)
    department_id: Optional[Union[int, float]]=None
    workload_hours: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFacultyId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    employee_id: str = Field(..., max_length=50)
    name: str = Field(..., max_length=100)
    department_id: Optional[Union[int, float]]=None
    workload_hours: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFacultySubjects(BaseModel):
    faculty_id: Optional[Union[int, float]]=None
    subject_id: Optional[Union[int, float]]=None
    assigned_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFacultySubjectsId(BaseModel):
    id: str = Field(..., max_length=100)
    faculty_id: Optional[Union[int, float]]=None
    subject_id: Optional[Union[int, float]]=None
    assigned_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetHolidaysIdQueryParams(BaseModel):
    """Query parameter validation for get_holidays_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSemestersIdQueryParams(BaseModel):
    """Query parameter validation for get_semesters_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFacultySubjectsIdQueryParams(BaseModel):
    """Query parameter validation for get_faculty_subjects_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSectionsIdQueryParams(BaseModel):
    """Query parameter validation for get_sections_id"""
    id: int = Field(..., ge=1, description="Id")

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


class DeleteSectionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_sections_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSubjectsIdQueryParams(BaseModel):
    """Query parameter validation for get_subjects_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSubjectsIdQueryParams(BaseModel):
    """Query parameter validation for delete_subjects_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDepartmentsIdQueryParams(BaseModel):
    """Query parameter validation for get_departments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDepartmentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_departments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStudentsIdQueryParams(BaseModel):
    """Query parameter validation for get_students_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStudentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_students_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTimetablesIdQueryParams(BaseModel):
    """Query parameter validation for get_timetables_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTimetablesIdQueryParams(BaseModel):
    """Query parameter validation for delete_timetables_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAuditLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_audit_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAuditLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_audit_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAttendanceIdQueryParams(BaseModel):
    """Query parameter validation for get_attendance_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAttendanceIdQueryParams(BaseModel):
    """Query parameter validation for delete_attendance_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetLeaveRequestsIdQueryParams(BaseModel):
    """Query parameter validation for get_leave_requests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLeaveRequestsIdQueryParams(BaseModel):
    """Query parameter validation for delete_leave_requests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteHolidaysIdQueryParams(BaseModel):
    """Query parameter validation for delete_holidays_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAcademicYearsIdQueryParams(BaseModel):
    """Query parameter validation for get_academic_years_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAcademicYearsIdQueryParams(BaseModel):
    """Query parameter validation for delete_academic_years_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCoursesIdQueryParams(BaseModel):
    """Query parameter validation for get_courses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCoursesIdQueryParams(BaseModel):
    """Query parameter validation for delete_courses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSemestersIdQueryParams(BaseModel):
    """Query parameter validation for delete_semesters_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFacultyIdQueryParams(BaseModel):
    """Query parameter validation for get_faculty_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFacultyIdQueryParams(BaseModel):
    """Query parameter validation for delete_faculty_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFacultySubjectsIdQueryParams(BaseModel):
    """Query parameter validation for delete_faculty_subjects_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
