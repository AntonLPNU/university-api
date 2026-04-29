from django.db import models


class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)
    building = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return self.name


class Teacher(models.Model):
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    email = models.EmailField(unique=True)

    # 1:N Department -> Teacher
    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="teachers"
    )

    # recursive 1:N Teacher -> Teacher
    mentor = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="mentees"
    )

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


# 1:1 Teacher <-> TeacherProfile
class TeacherProfile(models.Model):
    teacher = models.OneToOneField(
        Teacher,
        on_delete=models.CASCADE,
        related_name="profile"
    )
    phone = models.CharField(max_length=20, unique=True)
    academic_degree = models.CharField(max_length=100, blank=True)
    office_number = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return f"Profile of {self.teacher}"


class Group(models.Model):
    group_name = models.CharField(max_length=20, unique=True)

    # 1:N Department -> Group
    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="groups"
    )

    # 1:N Teacher -> Group
    curator = models.ForeignKey(
        Teacher,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="curated_groups"
    )

    def __str__(self):
        return self.group_name


class Student(models.Model):
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    birth_date = models.DateField()
    email = models.EmailField(unique=True)

    # 1:N Group -> Student
    group = models.ForeignKey(
        Group,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="students"
    )

    # M:N Student <-> Course Enrollment
    courses = models.ManyToManyField(
        "Course",
        through="Enrollment",
        related_name="students"
    )

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


# 1:1 Student <-> StudentCard
class StudentCard(models.Model):
    student = models.OneToOneField(
        Student,
        on_delete=models.CASCADE,
        related_name="card"
    )
    card_number = models.CharField(max_length=20, unique=True)
    issue_date = models.DateField()
    expires_at = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"{self.card_number} - {self.student}"


class Classroom(models.Model):
    room_number = models.CharField(max_length=20, unique=True)
    building = models.CharField(max_length=100)
    capacity = models.PositiveIntegerField()

    # 1:N Department -> Classroom
    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="classrooms"
    )

    def __str__(self):
        return f"{self.building} {self.room_number}"


class Course(models.Model):
    course_name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, unique=True)
    credits = models.PositiveIntegerField()

    # 1:N Department -> Course
    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="courses"
    )

    # M:N Teacher <-> Course 
    teachers = models.ManyToManyField(
        Teacher,
        through="TeachingAssignment",
        related_name="courses"
    )

    # self M:N Course <-> Course
    prerequisites = models.ManyToManyField(
        "self",
        symmetrical=False,
        blank=True,
        related_name="required_for"
    )

    def __str__(self):
        return f"{self.code} - {self.course_name}"


# 1:1 Course <-> CourseSyllabus
class CourseSyllabus(models.Model):
    course = models.OneToOneField(
        Course,
        on_delete=models.CASCADE,
        related_name="syllabus"
    )
    description = models.TextField()
    literature = models.TextField(blank=True)
    assessment_rules = models.TextField(blank=True)

    def __str__(self):
        return f"Syllabus for {self.course}"


# M:N Student <-> Course
class Enrollment(models.Model):
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name="enrollments"
    )
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="enrollments"
    )
    semester = models.PositiveIntegerField(default=1)
    academic_year = models.CharField(max_length=9, default="2025/2026")
    enrolled_at = models.DateField(auto_now_add=True)
    status = models.CharField(
        max_length=20,
        choices=[
            ("active", "Active"),
            ("completed", "Completed"),
            ("dropped", "Dropped"),
        ],
        default="active",
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["student", "course", "academic_year", "semester"],
                name="uniq_student_course_year_semester"
            )
        ]

    def __str__(self):
        return f"{self.student} -> {self.course}"


# M:N Teacher <-> Course
class TeachingAssignment(models.Model):
    teacher = models.ForeignKey(
        Teacher,
        on_delete=models.CASCADE,
        related_name="teaching_assignments"
    )
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="teaching_assignments"
    )
    role = models.CharField(
        max_length=30,
        choices=[
            ("lecturer", "Lecturer"),
            ("assistant", "Assistant"),
            ("lab_teacher", "Lab Teacher"),
        ],
        default="lecturer",
    )
    semester = models.PositiveIntegerField(default=1)
    academic_year = models.CharField(max_length=9, default="2025/2026")

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["teacher", "course", "role", "academic_year", "semester"],
                name="uniq_teacher_course_role_year_semester"
            )
        ]

    def __str__(self):
        return f"{self.teacher} teaches {self.course} ({self.role})"


class ScheduleEntry(models.Model):
    # 1:N TeachingAssignment -> ScheduleEntry
    teaching_assignment = models.ForeignKey(
        TeachingAssignment,
        on_delete=models.CASCADE,
        related_name="schedule_entries"
    )

    # 1:N Group -> ScheduleEntry
    group = models.ForeignKey(
        Group,
        on_delete=models.CASCADE,
        related_name="schedule_entries"
    )

    # 1:N Classroom -> ScheduleEntry
    classroom = models.ForeignKey(
        Classroom,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="schedule_entries"
    )

    day_of_week = models.CharField(
        max_length=15,
        choices=[
            ("monday", "Monday"),
            ("tuesday", "Tuesday"),
            ("wednesday", "Wednesday"),
            ("thursday", "Thursday"),
            ("friday", "Friday"),
            ("saturday", "Saturday"),
        ]
    )
    start_time = models.TimeField()
    end_time = models.TimeField()
    lesson_type = models.CharField(
        max_length=20,
        choices=[
            ("lecture", "Lecture"),
            ("practice", "Practice"),
            ("lab", "Lab"),
        ],
        default="lecture",
    )

    def __str__(self):
        return f"{self.group} - {self.teaching_assignment.course} - {self.day_of_week}"


class Grade(models.Model):
    # 1:N Enrollment -> Grade
    enrollment = models.ForeignKey(
        Enrollment,
        on_delete=models.CASCADE,
        related_name="grades"
    )
    value = models.DecimalField(max_digits=5, decimal_places=2)
    grade_type = models.CharField(
        max_length=30,
        choices=[
            ("exam", "Exam"),
            ("test", "Test"),
            ("lab", "Lab"),
            ("module", "Module"),
        ]
    )
    date_assigned = models.DateField()

    def __str__(self):
        return f"{self.enrollment} - {self.value}"


class Attendance(models.Model):
    # 1:N Enrollment -> Attendance
    enrollment = models.ForeignKey(
        Enrollment,
        on_delete=models.CASCADE,
        related_name="attendance_records"
    )

    # 1:N ScheduleEntry -> Attendance
    schedule_entry = models.ForeignKey(
        ScheduleEntry,
        on_delete=models.CASCADE,
        related_name="attendance_records"
    )

    date = models.DateField()
    present = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["enrollment", "schedule_entry", "date"],
                name="uniq_attendance_per_class"
            )
        ]

    def __str__(self):
        state = "Present" if self.present else "Absent"
        return f"{self.enrollment} - {self.date} - {state}"


class Assignment(models.Model):
    # 1:N Course -> Assignment
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="assignments"
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    due_date = models.DateField()
    max_score = models.DecimalField(max_digits=5, decimal_places=2, default=100)

    def __str__(self):
        return self.title


class Submission(models.Model):
    # 1:N Assignment -> Submission
    assignment = models.ForeignKey(
        Assignment,
        on_delete=models.CASCADE,
        related_name="submissions"
    )

    # 1:N Student -> Submission
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name="submissions"
    )

    submitted_at = models.DateTimeField(auto_now_add=True)
    file_url = models.URLField(blank=True)
    score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    comment = models.TextField(blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["assignment", "student"],
                name="uniq_assignment_student"
            )
        ]

    def __str__(self):
        return f"{self.student} -> {self.assignment}"
