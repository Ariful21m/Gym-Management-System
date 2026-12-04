from django.conf import settings
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import AdminLoginForm, CourseForm, LoginForm, RegisterForm
from .models import Course, Enrollment


def _courses_with_counts():
    return Course.objects.filter(is_active=True).annotate(num_enrolled=Count("enrollments"))


# ---------- Public ----------
def home(request):
    courses = _courses_with_counts()[:6]
    stats = {
        "classes": Course.objects.filter(is_active=True).count(),
        "members": User.objects.filter(is_staff=False).count(),
        "enrollments": Enrollment.objects.count(),
    }
    return render(request, "gym/home.html", {"courses": courses, "stats": stats})


# ---------- Auth (members) ----------
def register_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome to IronPulse, {user.username}! Pick up to "
                                  f"{settings.MAX_CLASSES_PER_MEMBER} classes to get started.")
        return redirect("course_list")
    return render(request, "gym/register.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("admin_dashboard" if request.user.is_staff else "dashboard")
    form = LoginForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = authenticate(request, username=form.cleaned_data["username"],
                            password=form.cleaned_data["password"])
        if user is not None:
            login(request, user)
            next_url = request.GET.get("next")
            if next_url and next_url.startswith("/"):
                return redirect(next_url)
            return redirect("admin_dashboard" if user.is_staff else "dashboard")
        messages.error(request, "Invalid username or password.")
    return render(request, "gym/login.html", {"form": form})


@require_POST
def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect("home")


def admin_login_view(request):
    form = AdminLoginForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = authenticate(request, username=form.cleaned_data["username"],
                            password=form.cleaned_data["password"])
        if user is not None and user.is_staff:
            login(request, user)
            return redirect("admin_dashboard")
        messages.error(request, "Staff credentials required.")
    return render(request, "gym/admin_login.html", {"form": form})


# ---------- Member pages ----------
@login_required
def course_list(request):
    q = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    courses = _courses_with_counts()
    if q:
        courses = courses.filter(Q(name__icontains=q) | Q(description__icontains=q) | Q(trainer__icontains=q))
    if category:
        courses = courses.filter(category=category)
    enrolled_ids = set(request.user.enrollments.values_list("course_id", flat=True))
    return render(request, "gym/course_list.html", {
        "courses": courses,
        "enrolled_ids": enrolled_ids,
        "q": q,
        "category": category,
        "categories": Course.Category.choices,
        "max_classes": settings.MAX_CLASSES_PER_MEMBER,
        "my_count": len(enrolled_ids),
    })


@login_required
def dashboard(request):
    if request.user.is_staff:
        return redirect("admin_dashboard")
    enrollments = (request.user.enrollments.select_related("course")
                   .annotate(num=Count("course__enrollments")))
    used = enrollments.count()
    slots = [True] * used + [False] * max(settings.MAX_CLASSES_PER_MEMBER - used, 0)
    return render(request, "gym/dashboard.html", {
        "enrollments": enrollments,
        "max_classes": settings.MAX_CLASSES_PER_MEMBER,
        "slots": slots,
    })


@login_required
@require_POST
def enroll_course(request, course_id):
    """Enrol the member, enforcing capacity and the per-member class limit."""
    with transaction.atomic():
        course = get_object_or_404(Course.objects.select_for_update(), id=course_id, is_active=True)
        if Enrollment.objects.filter(course=course, user=request.user).exists():
            messages.warning(request, f"You are already enrolled in {course.name}.")
        elif Enrollment.objects.filter(course=course).count() >= course.enrollment_limit:
            messages.error(request, f"{course.name} is full. Try another class or check back later.")
        elif Enrollment.objects.filter(user=request.user).count() >= settings.MAX_CLASSES_PER_MEMBER:
            messages.error(request, f"You can join at most {settings.MAX_CLASSES_PER_MEMBER} classes. "
                                    "Leave one before joining another.")
        else:
            try:
                Enrollment.objects.create(user=request.user, course=course)
                messages.success(request, f"You're in! Enrolled in {course.name}.")
            except IntegrityError:
                messages.warning(request, f"You are already enrolled in {course.name}.")
    return redirect(request.POST.get("next") or "course_list")


@login_required
@require_POST
def unenroll_course(request, course_id):
    deleted, _ = Enrollment.objects.filter(user=request.user, course_id=course_id).delete()
    if deleted:
        messages.info(request, "You left the class.")
    return redirect(request.POST.get("next") or "dashboard")


# ---------- Staff pages ----------
@staff_member_required(login_url="admin_login")
def admin_dashboard(request):
    courses = Course.objects.annotate(num_enrolled=Count("enrollments")).order_by("-num_enrolled", "name")
    enrollments = Enrollment.objects.select_related("user", "course")
    course_filter = request.GET.get("course")
    if course_filter:
        enrollments = enrollments.filter(course_id=course_filter)
    total_seats = sum(c.enrollment_limit for c in courses if c.is_active)
    total_enrolled = sum(c.num_enrolled for c in courses if c.is_active)
    stats = {
        "members": User.objects.filter(is_staff=False).count(),
        "classes": sum(1 for c in courses if c.is_active),
        "enrollments": Enrollment.objects.count(),
        "occupancy": round(total_enrolled * 100 / total_seats) if total_seats else 0,
        "full": sum(1 for c in courses if c.is_active and c.is_full),
    }
    return render(request, "gym/admin_dashboard.html", {
        "courses": courses,
        "enrollments": enrollments[:200],
        "stats": stats,
        "course_filter": course_filter,
    })


@staff_member_required(login_url="admin_login")
def course_create(request):
    form = CourseForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        course = form.save()
        messages.success(request, f"Class “{course.name}” created.")
        return redirect("admin_dashboard")
    return render(request, "gym/course_form.html", {"form": form, "title": "Add a class"})


@staff_member_required(login_url="admin_login")
def course_edit(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    form = CourseForm(request.POST or None, request.FILES or None, instance=course)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, f"Class “{course.name}” updated.")
        return redirect("admin_dashboard")
    return render(request, "gym/course_form.html", {"form": form, "title": f"Edit {course.name}", "course": course})


@staff_member_required(login_url="admin_login")
@require_POST
def remove_enrollment(request, enrollment_id):
    enrollment = get_object_or_404(Enrollment, id=enrollment_id)
    name = f"{enrollment.user.username} from {enrollment.course.name}"
    enrollment.delete()
    messages.success(request, f"Removed {name}.")
    return redirect("admin_dashboard")
