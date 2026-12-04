from django.contrib import admin
from django.db.models import Count

from .models import Course, Enrollment


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "level", "trainer", "schedule", "enrolled", "enrollment_limit", "is_active")
    list_filter = ("category", "level", "is_active")
    search_fields = ("name", "trainer")

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(num_enrolled=Count("enrollments"))

    @admin.display(ordering="num_enrolled")
    def enrolled(self, obj):
        return obj.num_enrolled


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ("user", "course", "enrolled_at")
    list_filter = ("course",)
    search_fields = ("user__username", "course__name")
    date_hierarchy = "enrolled_at"
