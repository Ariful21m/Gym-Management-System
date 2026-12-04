from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Course, Enrollment


@override_settings(MAX_CLASSES_PER_MEMBER=3)
class EnrollmentRulesTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("member", password="Strong@pass1")
        self.client.login(username="member", password="Strong@pass1")
        self.course = Course.objects.create(name="Yoga", description="Calm", enrollment_limit=2)

    def enroll(self, course):
        return self.client.post(reverse("enroll_course", args=[course.id]))

    def test_member_can_enroll(self):
        self.enroll(self.course)
        self.assertTrue(Enrollment.objects.filter(user=self.user, course=self.course).exists())

    def test_enroll_requires_post(self):
        r = self.client.get(reverse("enroll_course", args=[self.course.id]))
        self.assertEqual(r.status_code, 405)
        self.assertFalse(Enrollment.objects.exists())

    def test_no_duplicate_enrollment(self):
        self.enroll(self.course)
        self.enroll(self.course)
        self.assertEqual(Enrollment.objects.filter(user=self.user).count(), 1)

    def test_capacity_is_enforced(self):
        for name in ("a", "b"):
            Enrollment.objects.create(user=User.objects.create_user(name), course=self.course)
        self.enroll(self.course)
        self.assertFalse(Enrollment.objects.filter(user=self.user).exists())

    def test_member_class_limit(self):
        for i in range(3):
            self.enroll(Course.objects.create(name=f"C{i}", description="x"))
        self.enroll(self.course)
        self.assertEqual(Enrollment.objects.filter(user=self.user).count(), 3)

    def test_leave_class(self):
        self.enroll(self.course)
        self.client.post(reverse("unenroll_course", args=[self.course.id]))
        self.assertFalse(Enrollment.objects.exists())


class AccessTests(TestCase):
    def test_classes_require_login(self):
        r = self.client.get(reverse("course_list"))
        self.assertEqual(r.status_code, 302)

    def test_staff_dashboard_blocks_members(self):
        User.objects.create_user("m", password="Strong@pass1")
        self.client.login(username="m", password="Strong@pass1")
        r = self.client.get(reverse("admin_dashboard"))
        self.assertEqual(r.status_code, 302)

    def test_staff_dashboard_for_staff(self):
        User.objects.create_user("s", password="Strong@pass1", is_staff=True)
        self.client.login(username="s", password="Strong@pass1")
        self.assertEqual(self.client.get(reverse("admin_dashboard")).status_code, 200)

    def test_home_is_public(self):
        Course.objects.create(name="Spin", description="Cycle", monthly_fee=1200)
        r = self.client.get(reverse("home"))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Spin")

    def test_register_creates_and_logs_in(self):
        r = self.client.post(reverse("register"), {
            "username": "newbie", "first_name": "New", "last_name": "Bie", "email": "n@example.com",
            "password1": "Strong@pass1", "password2": "Strong@pass1"})
        self.assertRedirects(r, reverse("course_list"))
        self.assertTrue(User.objects.filter(username="newbie").exists())
