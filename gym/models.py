from django.contrib.auth.models import User
from django.db import models


class Course(models.Model):
    """A gym class or training programme that members can join."""

    class Level(models.TextChoices):
        BEGINNER = "beginner", "Beginner"
        INTERMEDIATE = "intermediate", "Intermediate"
        ADVANCED = "advanced", "Advanced"
        ALL = "all", "All levels"

    class Category(models.TextChoices):
        STRENGTH = "strength", "Strength"
        CARDIO = "cardio", "Cardio"
        MIND_BODY = "mind_body", "Mind & body"
        COMBAT = "combat", "Combat"
        HIIT = "hiit", "HIIT"

    name = models.CharField(max_length=100, unique=True)
    description = models.TextField()
    image = models.ImageField(upload_to="course_images/", blank=True, null=True)
    enrollment_limit = models.PositiveIntegerField(default=20)
    trainer = models.CharField(max_length=100, blank=True)
    schedule = models.CharField(max_length=100, blank=True, help_text="e.g. Sun, Tue, Thu · 7:00 AM")
    duration_minutes = models.PositiveIntegerField(default=60)
    level = models.CharField(max_length=20, choices=Level.choices, default=Level.ALL)
    category = models.CharField(max_length=20, choices=Category.choices, default=Category.STRENGTH)
    monthly_fee = models.PositiveIntegerField(default=0, help_text="Monthly fee in BDT (0 = included in membership)")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True, null=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    @property
    def enrolled_count(self):
        # Uses the annotated value when the queryset provides one (avoids N+1 queries)
        annotated = getattr(self, "num_enrolled", None)
        return annotated if annotated is not None else self.enrollments.count()

    @property
    def seats_left(self):
        return max(self.enrollment_limit - self.enrolled_count, 0)

    @property
    def is_full(self):
        return self.seats_left == 0

    @property
    def fill_percent(self):
        if not self.enrollment_limit:
            return 100
        return min(round(self.enrolled_count * 100 / self.enrollment_limit), 100)


class Enrollment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="enrollments")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="enrollments")
    enrolled_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "course")  # prevent duplicate enrolments
        ordering = ["-enrolled_at"]

    def __str__(self):
        return f"{self.user.username} -> {self.course.name}"
