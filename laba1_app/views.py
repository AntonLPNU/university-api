from rest_framework import viewsets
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
from .serializers import (
    DepartmentSerializer,
    TeacherSerializer,
    TeacherProfileSerializer,
    GroupSerializer,
    StudentSerializer,
    StudentCardSerializer,
    ClassroomSerializer,
    CourseSerializer,
    CourseSyllabusSerializer,
    EnrollmentSerializer,
    TeachingAssignmentSerializer,
    ScheduleEntrySerializer,
    GradeSerializer,
    AttendanceSerializer,
    AssignmentSerializer,
    SubmissionSerializer,
)


class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer


class TeacherViewSet(viewsets.ModelViewSet):
    queryset = Teacher.objects.all()
    serializer_class = TeacherSerializer


class TeacherProfileViewSet(viewsets.ModelViewSet):
    queryset = TeacherProfile.objects.all()
    serializer_class = TeacherProfileSerializer


class GroupViewSet(viewsets.ModelViewSet):
    queryset = Group.objects.all()
    serializer_class = GroupSerializer


class StudentViewSet(viewsets.ModelViewSet):
    queryset = Student.objects.all()
    serializer_class = StudentSerializer


class StudentCardViewSet(viewsets.ModelViewSet):
    queryset = StudentCard.objects.all()
    serializer_class = StudentCardSerializer


class ClassroomViewSet(viewsets.ModelViewSet):
    queryset = Classroom.objects.all()
    serializer_class = ClassroomSerializer


class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer


class CourseSyllabusViewSet(viewsets.ModelViewSet):
    queryset = CourseSyllabus.objects.all()
    serializer_class = CourseSyllabusSerializer


class EnrollmentViewSet(viewsets.ModelViewSet):
    queryset = Enrollment.objects.all()
    serializer_class = EnrollmentSerializer


class TeachingAssignmentViewSet(viewsets.ModelViewSet):
    queryset = TeachingAssignment.objects.all()
    serializer_class = TeachingAssignmentSerializer


class ScheduleEntryViewSet(viewsets.ModelViewSet):
    queryset = ScheduleEntry.objects.all()
    serializer_class = ScheduleEntrySerializer


class GradeViewSet(viewsets.ModelViewSet):
    queryset = Grade.objects.all()
    serializer_class = GradeSerializer


class AttendanceViewSet(viewsets.ModelViewSet):
    queryset = Attendance.objects.all()
    serializer_class = AttendanceSerializer


class AssignmentViewSet(viewsets.ModelViewSet):
    queryset = Assignment.objects.all()
    serializer_class = AssignmentSerializer


class SubmissionViewSet(viewsets.ModelViewSet):
    queryset = Submission.objects.all()
    serializer_class = SubmissionSerializer