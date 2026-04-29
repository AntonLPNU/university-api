from django.contrib import admin
from .models import (
    Department,
    Teacher,
    TeacherProfile,
    Group,
    Student,
    StudentCard,
    Classroom,
    Course,
    CourseSyllabus,
    Enrollment,
    TeachingAssignment,
    ScheduleEntry,
    Grade,
    Attendance,
    Assignment,
    Submission,
)


admin.site.register(Department)
admin.site.register(Teacher)
admin.site.register(TeacherProfile)
admin.site.register(Group)
admin.site.register(Student)
admin.site.register(StudentCard)
admin.site.register(Classroom)
admin.site.register(Course)
admin.site.register(CourseSyllabus)
admin.site.register(Enrollment)
admin.site.register(TeachingAssignment)
admin.site.register(ScheduleEntry)
admin.site.register(Grade)
admin.site.register(Attendance)
admin.site.register(Assignment)
admin.site.register(Submission)