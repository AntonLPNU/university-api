from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    DepartmentViewSet,
    TeacherViewSet,
    TeacherProfileViewSet,
    GroupViewSet,
    StudentViewSet,
    StudentCardViewSet,
    ClassroomViewSet,
    CourseViewSet,
    CourseSyllabusViewSet,
    EnrollmentViewSet,
    TeachingAssignmentViewSet,
    ScheduleEntryViewSet,
    GradeViewSet,
    AttendanceViewSet,
    AssignmentViewSet,
    SubmissionViewSet,
)

router = DefaultRouter()

router.register(r"departments", DepartmentViewSet)
router.register(r"teachers", TeacherViewSet)
router.register(r"teacher-profiles", TeacherProfileViewSet)
router.register(r"groups", GroupViewSet)
router.register(r"students", StudentViewSet)
router.register(r"student-cards", StudentCardViewSet)
router.register(r"classrooms", ClassroomViewSet)
router.register(r"courses", CourseViewSet)
router.register(r"course-syllabuses", CourseSyllabusViewSet)
router.register(r"enrollments", EnrollmentViewSet)
router.register(r"teaching-assignments", TeachingAssignmentViewSet)
router.register(r"schedule-entries", ScheduleEntryViewSet)
router.register(r"grades", GradeViewSet)
router.register(r"attendance", AttendanceViewSet)
router.register(r"assignments", AssignmentViewSet)
router.register(r"submissions", SubmissionViewSet)

urlpatterns = [
    path("", include(router.urls)),
]