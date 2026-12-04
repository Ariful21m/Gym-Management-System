"""Create demo classes, a demo member and a demo staff account.

    python manage.py seed_demo           # safe to run repeatedly
    python manage.py seed_demo --reset   # wipe enrolments and recreate demo data
"""
import random

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from gym.models import Course, Enrollment

CLASSES = [
    ("Strength Foundations", "strength", "beginner", "Rakib Hasan", "Sun, Tue, Thu · 7:00 AM", 60, 20, 0,
     "Learn the big lifts safely: squat, deadlift, bench and overhead press, with coached technique."),
    ("Powerlifting Club", "strength", "advanced", "Rakib Hasan", "Mon, Wed · 6:30 PM", 90, 12, 1500,
     "Programmed strength cycles for experienced lifters preparing to test their one-rep max."),
    ("HIIT Burn 30", "hiit", "all", "Nusrat Jahan", "Daily · 6:00 PM", 30, 25, 0,
     "Thirty minutes of intervals that raise your heart rate and build conditioning."),
    ("Spin & Sweat", "cardio", "intermediate", "Tanvir Ahmed", "Sat, Mon, Wed · 7:30 AM", 45, 18, 800,
     "High-energy indoor cycling with music, cadence drills and climbs."),
    ("Morning Yoga Flow", "mind_body", "all", "Farhana Islam", "Sun, Tue, Thu · 6:30 AM", 60, 15, 0,
     "Mobility, balance and breath work to start the day calm and focused."),
    ("Boxing Fundamentals", "combat", "beginner", "Sabbir Rahman", "Fri, Sat · 5:00 PM", 60, 14, 1200,
     "Stance, footwork and combinations on pads and bags. Gloves provided."),
    ("Core & Mobility", "mind_body", "beginner", "Farhana Islam", "Mon, Wed · 8:00 AM", 40, 20, 0,
     "Targeted core strength and joint mobility to support every other session."),
    ("Bootcamp Saturday", "hiit", "intermediate", "Nusrat Jahan", "Sat · 8:00 AM", 60, 10, 500,
     "Team circuits, sled pushes and carries. Expect to work hard and have fun."),
]

MEMBERS = ["arif", "mitu", "shuvo", "rafi", "tania", "nabil", "sadia", "imran", "lamia", "tamim",
           "rumana", "zahid", "fahim", "priya", "jony", "anika"]


class Command(BaseCommand):
    help = "Seed demo data (classes, members, enrolments) for local runs and the live demo."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Delete existing enrolments first")

    def handle(self, *args, **opts):
        if opts["reset"]:
            Enrollment.objects.all().delete()

        for name, cat, lvl, trainer, sched, dur, limit, fee, desc in CLASSES:
            Course.objects.update_or_create(name=name, defaults=dict(
                category=cat, level=lvl, trainer=trainer, schedule=sched, duration_minutes=dur,
                enrollment_limit=limit, monthly_fee=fee, description=desc, is_active=True))

        admin, created = User.objects.get_or_create(username="admin", defaults=dict(
            email="admin@ironpulse.example", first_name="Gym", last_name="Staff", is_staff=True, is_superuser=False))
        # Demo staff can use the staff dashboard but has no Django-admin permissions,
        # so public visitors can't delete users or change settings. Create your own
        # private superuser with `python manage.py createsuperuser`.
        admin.is_staff, admin.is_superuser = True, False
        if created or opts["reset"]:
            admin.set_password("Admin@2026")
        admin.save()

        demo, created = User.objects.get_or_create(username="demo", defaults=dict(
            email="demo@ironpulse.example", first_name="Demo", last_name="Member"))
        if created or opts["reset"]:
            demo.set_password("Demo@2026"); demo.save()

        rng = random.Random(42)
        courses = list(Course.objects.all())
        for uname in MEMBERS:
            u, created = User.objects.get_or_create(username=uname, defaults=dict(
                email=f"{uname}@example.com", first_name=uname.title()))
            if created:
                u.set_unusable_password(); u.save()
            for c in rng.sample(courses, k=rng.randint(1, 3)):
                if c.enrollments.count() < c.enrollment_limit and u.enrollments.count() < 3:
                    Enrollment.objects.get_or_create(user=u, course=c)

        # Make one class full so the "Class full" state is visible in the demo
        full = Course.objects.get(name="Bootcamp Saturday")
        for uname in MEMBERS:
            if full.enrollments.count() >= full.enrollment_limit:
                break
            u = User.objects.get(username=uname)
            if u.enrollments.count() < 3:
                Enrollment.objects.get_or_create(user=u, course=full)

        self.stdout.write(self.style.SUCCESS(
            f"Seeded {Course.objects.count()} classes, {User.objects.count()} users, "
            f"{Enrollment.objects.count()} enrolments. Logins: demo/Demo@2026, admin/Admin@2026"))
