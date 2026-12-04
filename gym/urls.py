from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("admin-login/", views.admin_login_view, name="admin_login"),
    # members
    path("classes/", views.course_list, name="course_list"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("classes/<int:course_id>/enroll/", views.enroll_course, name="enroll_course"),
    path("classes/<int:course_id>/leave/", views.unenroll_course, name="unenroll_course"),
    # staff
    path("admin-dashboard/", views.admin_dashboard, name="admin_dashboard"),
    path("admin-dashboard/classes/new/", views.course_create, name="course_create"),
    path("admin-dashboard/classes/<int:course_id>/edit/", views.course_edit, name="course_edit"),
    path("admin-dashboard/enrollments/<int:enrollment_id>/remove/", views.remove_enrollment,
         name="remove_enrollment"),
]
