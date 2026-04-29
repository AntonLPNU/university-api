from __future__ import annotations

import random
from datetime import date, timedelta, time

from django.core.management.base import BaseCommand
from django.db import transaction

from laba1_app.models import (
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


class Command(BaseCommand):
    help = "Fill university database with demo data"

    def add_arguments(self, parser):
        parser.add_argument("--departments", type=int, default=6)
        parser.add_argument("--teachers", type=int, default=60)
        parser.add_argument("--groups", type=int, default=18)
        parser.add_argument("--students", type=int, default=120)
        parser.add_argument("--classrooms", type=int, default=40)
        parser.add_argument("--courses", type=int, default=35)
        parser.add_argument("--assignments-per-course", type=int, default=4)
        parser.add_argument("--clear", action="store_true")

    @transaction.atomic
    def handle(self, *args, **options):
        random.seed(42)

        if options["clear"]:
            self.stdout.write("Deleting old data...")
            self._clear_data()

        departments = self._create_departments(options["departments"])
        teachers = self._create_teachers(options["teachers"], departments)
        self._create_teacher_profiles(teachers)
        self._assign_mentors(teachers)

        groups = self._create_groups(options["groups"], departments, teachers)
        students = self._create_students(options["students"], groups)
        self._create_student_cards(students)

        classrooms = self._create_classrooms(options["classrooms"], departments)
        courses = self._create_courses(options["courses"], departments)
        self._create_course_syllabi(courses)
        self._add_prerequisites(courses)

        teaching_assignments = self._create_teaching_assignments(teachers, courses)
        schedule_entries = self._create_schedule_entries(teaching_assignments, groups, classrooms)

        enrollments = self._create_enrollments(students, courses)
        self._create_grades(enrollments)
        self._create_attendance(enrollments, schedule_entries)

        assignments = self._create_assignments(courses, options["assignments_per_course"])
        self._create_submissions(assignments, students)

        self.stdout.write(self.style.SUCCESS("Database successfully seeded."))

    def _clear_data(self) -> None:
        Submission.objects.all().delete()
        Assignment.objects.all().delete()
        Attendance.objects.all().delete()
        Grade.objects.all().delete()
        ScheduleEntry.objects.all().delete()
        TeachingAssignment.objects.all().delete()
        Enrollment.objects.all().delete()
        CourseSyllabus.objects.all().delete()
        Course.objects.all().delete()
        Classroom.objects.all().delete()
        StudentCard.objects.all().delete()
        Student.objects.all().delete()
        Group.objects.all().delete()
        TeacherProfile.objects.all().delete()
        Teacher.objects.all().delete()
        Department.objects.all().delete()

    def _create_departments(self, count: int) -> list[Department]:
        dept_names = [
            "Computer Science",
            "Software Engineering",
            "Cybersecurity",
            "Applied Mathematics",
            "Electronics",
            "Information Systems",
            "Artificial Intelligence",
            "Robotics",
            "Networks",
            "Physics",
        ]
        buildings = ["A", "B", "C", "D", "E", "F"]

        departments = []
        for i in range(count):
            departments.append(
                Department(
                    name=dept_names[i % len(dept_names)] + (f" {i+1}" if i >= len(dept_names) else ""),
                    building=f"Building {buildings[i % len(buildings)]}",
                )
            )
        Department.objects.bulk_create(departments)
        return list(Department.objects.all())

    def _create_teachers(self, count: int, departments: list[Department]) -> list[Teacher]:
        first_names = [
            "Andrii", "Oleh", "Taras", "Ivan", "Maksym", "Roman", "Yurii", "Dmytro",
            "Olha", "Iryna", "Natalia", "Sofiia", "Marta", "Tetiana", "Anastasiia"
        ]
        last_names = [
            "Shevchenko", "Koval", "Melnyk", "Boyko", "Tkachenko", "Kravets", "Mazur",
            "Klymenko", "Savchuk", "Hnatiuk", "Pavliuk", "Bondar", "Lysenko"
        ]

        teachers = []
        for i in range(count):
            fn = random.choice(first_names)
            ln = random.choice(last_names)
            teachers.append(
                Teacher(
                    first_name=fn,
                    last_name=ln,
                    email=f"teacher{i+1}@university.edu",
                    department=random.choice(departments),
                )
            )
        Teacher.objects.bulk_create(teachers)
        return list(Teacher.objects.all())

    def _create_teacher_profiles(self, teachers: list[Teacher]) -> None:
        degrees = ["PhD", "Associate Professor", "Professor", "Senior Lecturer", "Assistant"]
        profiles = []
        for i, teacher in enumerate(teachers, start=1):
            profiles.append(
                TeacherProfile(
                    teacher=teacher,
                    phone=f"+3806700{i:04d}",
                    academic_degree=random.choice(degrees),
                    office_number=f"{random.randint(100, 499)}",
                )
            )
        TeacherProfile.objects.bulk_create(profiles)

    def _assign_mentors(self, teachers: list[Teacher]) -> None:
        for teacher in teachers:
            if random.random() < 0.65:
                possible = [t for t in teachers if t.id != teacher.id]
                if possible:
                    teacher.mentor = random.choice(possible)
        Teacher.objects.bulk_update(teachers, ["mentor"])

    def _create_groups(
        self,
        count: int,
        departments: list[Department],
        teachers: list[Teacher],
    ) -> list[Group]:
        groups = []
        for i in range(count):
            dept = random.choice(departments)
            curator_choices = [t for t in teachers if t.department_id == dept.id] or teachers
            groups.append(
                Group(
                    group_name=f"CS-{101 + i}",
                    department=dept,
                    curator=random.choice(curator_choices),
                )
            )
        Group.objects.bulk_create(groups)
        return list(Group.objects.all())

    def _create_students(self, count: int, groups: list[Group]) -> list[Student]:
        first_names = [
            "Artem", "Bogdan", "Volodymyr", "Denys", "Yaroslav", "Maksym", "Mykhailo",
            "Alina", "Kateryna", "Diana", "Yuliia", "Veronika", "Solomiia", "Nadiia"
        ]
        last_names = [
            "Kovalchuk", "Marchenko", "Kostenko", "Kozak", "Polishchuk",
            "Tymoshenko", "Horbach", "Martyniuk", "Danyliuk", "Chornyi"
        ]

        base_birth = date(2003, 1, 1)
        students = []
        for i in range(count):
            birth = base_birth + timedelta(days=random.randint(0, 1500))
            students.append(
                Student(
                    first_name=random.choice(first_names),
                    last_name=random.choice(last_names),
                    birth_date=birth,
                    email=f"student{i+1}@student.edu",
                    group=random.choice(groups),
                )
            )
        Student.objects.bulk_create(students)
        return list(Student.objects.all())

    def _create_student_cards(self, students: list[Student]) -> None:
        cards = []
        for i, student in enumerate(students, start=1):
            issue = date(2024, 9, 1)
            cards.append(
                StudentCard(
                    student=student,
                    card_number=f"SC-{20250000 + i}",
                    issue_date=issue,
                    expires_at=date(2029, 6, 30),
                )
            )
        StudentCard.objects.bulk_create(cards)

    def _create_classrooms(self, count: int, departments: list[Department]) -> list[Classroom]:
        classrooms = []
        for i in range(count):
            dep = random.choice(departments)
            classrooms.append(
                Classroom(
                    room_number=f"{100 + i}",
                    building=f"Building {chr(65 + (i % 6))}",
                    capacity=random.choice([20, 25, 30, 40, 60, 100]),
                    department=dep,
                )
            )
        Classroom.objects.bulk_create(classrooms)
        return list(Classroom.objects.all())

    def _create_courses(self, count: int, departments: list[Department]) -> list[Course]:
        course_names = [
            "Programming", "Databases", "Algorithms", "Data Structures", "Computer Networks",
            "Operating Systems", "Mathematical Analysis", "Physics", "Discrete Mathematics",
            "Web Development", "Machine Learning", "Computer Architecture", "Cybersecurity",
            "Linear Algebra", "Software Testing", "Mobile Development", "Probability Theory",
            "Artificial Intelligence", "Digital Electronics", "Statistics",
        ]
        courses = []
        for i in range(count):
            name = course_names[i % len(course_names)]
            courses.append(
                Course(
                    course_name=f"{name} {i+1}" if i >= len(course_names) else name,
                    code=f"CRS-{1000 + i}",
                    credits=random.choice([3, 4, 5, 6]),
                    department=random.choice(departments),
                )
            )
        Course.objects.bulk_create(courses)
        return list(Course.objects.all())

    def _create_course_syllabi(self, courses: list[Course]) -> None:
        syllabi = []
        for course in courses:
            syllabi.append(
                CourseSyllabus(
                    course=course,
                    description=f"Syllabus for {course.course_name}.",
                    literature="Basic textbook, lecture notes, practice materials.",
                    assessment_rules="Labs 40%, tests 20%, exam 40%.",
                )
            )
        CourseSyllabus.objects.bulk_create(syllabi)

    def _add_prerequisites(self, courses: list[Course]) -> None:
        for i, course in enumerate(courses):
            if i >= 2 and random.random() < 0.55:
                prereq_count = random.randint(1, min(2, i))
                for prereq in random.sample(courses[:i], prereq_count):
                    if prereq.id != course.id:
                        course.prerequisites.add(prereq)

    def _create_teaching_assignments(
        self,
        teachers: list[Teacher],
        courses: list[Course],
    ) -> list[TeachingAssignment]:
        roles = ["lecturer", "assistant", "lab_teacher"]
        items = []
        for course in courses:
            suitable = [t for t in teachers if t.department_id == course.department_id] or teachers
            selected_teachers = random.sample(suitable, k=min(random.randint(1, 3), len(suitable)))
            chosen_roles = roles[: len(selected_teachers)]
            for teacher, role in zip(selected_teachers, chosen_roles):
                items.append(
                    TeachingAssignment(
                        teacher=teacher,
                        course=course,
                        role=role,
                        semester=random.choice([1, 2]),
                        academic_year="2025/2026",
                    )
                )
        TeachingAssignment.objects.bulk_create(items)
        return list(TeachingAssignment.objects.all())

    def _create_schedule_entries(
        self,
        teaching_assignments: list[TeachingAssignment],
        groups: list[Group],
        classrooms: list[Classroom],
    ) -> list[ScheduleEntry]:
        day_choices = ["monday", "tuesday", "wednesday", "thursday", "friday"]
        time_slots = [
            (time(8, 30), time(10, 0)),
            (time(10, 15), time(11, 45)),
            (time(12, 0), time(13, 30)),
            (time(14, 0), time(15, 30)),
        ]
        lesson_types = ["lecture", "practice", "lab"]

        entries = []
        for ta in teaching_assignments:
            for _ in range(random.randint(1, 3)):
                entries.append(
                    ScheduleEntry(
                        teaching_assignment=ta,
                        group=random.choice(groups),
                        classroom=random.choice(classrooms),
                        day_of_week=random.choice(day_choices),
                        start_time=random.choice(time_slots)[0],
                        end_time=random.choice(time_slots)[1],
                        lesson_type=random.choice(lesson_types),
                    )
                )
        ScheduleEntry.objects.bulk_create(entries)
        return list(ScheduleEntry.objects.all())

    def _create_enrollments(self, students: list[Student], courses: list[Course]) -> list[Enrollment]:
        items = []
        for student in students:
            selected_courses = random.sample(courses, k=random.randint(4, 8))
            for course in selected_courses:
                items.append(
                    Enrollment(
                        student=student,
                        course=course,
                        semester=random.choice([1, 2]),
                        academic_year="2025/2026",
                        status=random.choice(["active", "active", "active", "completed"]),
                    )
                )
        Enrollment.objects.bulk_create(items)
        return list(Enrollment.objects.all())

    def _create_grades(self, enrollments: list[Enrollment]) -> None:
        grade_types = ["exam", "test", "lab", "module"]
        items = []
        for enrollment in enrollments:
            for _ in range(random.randint(2, 5)):
                items.append(
                    Grade(
                        enrollment=enrollment,
                        value=round(random.uniform(60, 100), 2),
                        grade_type=random.choice(grade_types),
                        date_assigned=date(2025, random.randint(1, 12), random.randint(1, 28)),
                    )
                )
        Grade.objects.bulk_create(items)

    def _create_attendance(
        self,
        enrollments: list[Enrollment],
        schedule_entries: list[ScheduleEntry],
    ) -> None:
        items = []
        chosen_enrollments = random.sample(enrollments, k=min(len(enrollments), 200))
        chosen_schedules = random.sample(schedule_entries, k=min(len(schedule_entries), 60)) if schedule_entries else []

        for enrollment in chosen_enrollments:
            for schedule in random.sample(chosen_schedules, k=min(len(chosen_schedules), random.randint(3, 8))):
                for _ in range(random.randint(1, 3)):
                    items.append(
                        Attendance(
                            enrollment=enrollment,
                            schedule_entry=schedule,
                            date=date(2025, random.randint(1, 12), random.randint(1, 28)),
                            present=random.choice([True, True, True, False]),
                        )
                    )

        unique_map = {}
        for item in items:
            key = (item.enrollment_id, item.schedule_entry_id, item.date)
            unique_map[key] = item
        Attendance.objects.bulk_create(list(unique_map.values()))

    def _create_assignments(self, courses: list[Course], per_course: int) -> list[Assignment]:
        titles = ["Lab Work", "Module Test", "Course Project", "Homework", "Essay"]
        items = []
        for course in courses:
            for i in range(per_course):
                items.append(
                    Assignment(
                        course=course,
                        title=f"{random.choice(titles)} {i + 1}",
                        description=f"Assignment for {course.course_name}.",
                        due_date=date(2025, random.randint(1, 12), random.randint(1, 28)),
                        max_score=100,
                    )
                )
        Assignment.objects.bulk_create(items)
        return list(Assignment.objects.all())

    def _create_submissions(self, assignments: list[Assignment], students: list[Student]) -> None:
        items = []
        for assignment in assignments:
            selected_students = random.sample(students, k=min(len(students), random.randint(15, 35)))
            for student in selected_students:
                items.append(
                    Submission(
                        assignment=assignment,
                        student=student,
                        file_url=f"https://example.com/files/{assignment.id}_{student.id}.pdf",
                        score=round(random.uniform(55, 100), 2),
                        comment=random.choice(["Good", "Accepted", "Needs improvement", "Well done"]),
                    )
                )

        unique_map = {}
        for item in items:
            key = (item.assignment_id, item.student_id)
            unique_map[key] = item
        Submission.objects.bulk_create(list(unique_map.values()))