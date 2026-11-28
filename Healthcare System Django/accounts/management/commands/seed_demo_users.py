import secrets

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand
from django.db import transaction

from accounts.models import AccountProfile

User = get_user_model()


DEMO_USERS = (
    {
        "username": "demo_admin_1",
        "first_name": "Avery",
        "last_name": "Morgan",
        "email": "avery.morgan@example.test",
        "role": "admin",
        "phone_number": "555-0101",
        "address": "100 Demo Avenue",
    },
    {
        "username": "demo_admin_2",
        "first_name": "Jordan",
        "last_name": "Lee",
        "email": "jordan.lee@example.test",
        "role": "admin",
        "phone_number": "555-0102",
        "address": "101 Demo Avenue",
    },
    {
        "username": "demo_doctor_1",
        "first_name": "Taylor",
        "last_name": "Patel",
        "email": "taylor.patel@example.test",
        "role": "doctor",
        "phone_number": "555-0201",
        "address": "200 Demo Clinic Road",
        "specialization": "Family Medicine",
        "license_number": "DEMO-DOC-001",
    },
    {
        "username": "demo_doctor_2",
        "first_name": "Casey",
        "last_name": "Chen",
        "email": "casey.chen@example.test",
        "role": "doctor",
        "phone_number": "555-0202",
        "address": "201 Demo Clinic Road",
        "specialization": "Pediatrics",
        "license_number": "DEMO-DOC-002",
    },
    {
        "username": "demo_patient_1",
        "first_name": "Riley",
        "last_name": "Brooks",
        "email": "riley.brooks@example.test",
        "role": "patient",
        "phone_number": "555-0301",
        "address": "300 Sample Street",
        "date_of_birth": "1990-04-12",
        "emergency_contact": "555-0391",
        "blood_group": "O+",
        "allergies": "None reported",
        "medical_history": "Demo record only",
    },
    {
        "username": "demo_patient_2",
        "first_name": "Quinn",
        "last_name": "Rivera",
        "email": "quinn.rivera@example.test",
        "role": "patient",
        "phone_number": "555-0302",
        "address": "301 Sample Street",
        "date_of_birth": "1985-09-23",
        "emergency_contact": "555-0392",
        "blood_group": "A+",
        "allergies": "None reported",
        "medical_history": "Demo record only",
    },
)


class Command(BaseCommand):
    help = "Create six fictional patient, doctor, and admin demo accounts."

    @transaction.atomic
    def handle(self, *args, **options):
        admin_group, _ = Group.objects.get_or_create(name="Healthcare Admins")
        admin_permissions = Permission.objects.filter(
            content_type__app_label__in=("auth", "accounts"),
            content_type__model__in=("user", "accountprofile"),
        )
        admin_group.permissions.set(admin_permissions)

        created_credentials = []
        for data in DEMO_USERS:
            profile_data = {
                key: value
                for key, value in data.items()
                if key not in {"username", "first_name", "last_name", "email", "role"}
            }
            user, created = User.objects.get_or_create(
                username=data["username"],
                defaults={
                    "first_name": data["first_name"],
                    "last_name": data["last_name"],
                    "email": data["email"],
                    "is_staff": data["role"] == "admin",
                },
            )
            if created:
                password = secrets.token_urlsafe(18)
                user.set_password(password)
                user.save()
                created_credentials.append((user.username, password))
            if data["role"] == "admin":
                user.is_staff = True
                user.save(update_fields=["is_staff"])
                user.groups.add(admin_group)

            AccountProfile.objects.update_or_create(
                user=user,
                defaults={"role": data["role"], **profile_data},
            )

        self.stdout.write(self.style.SUCCESS("Demo users are ready:"))
        for data in DEMO_USERS:
            self.stdout.write(f'{data["username"]}: {data["role"]}')
        if created_credentials:
            self.stdout.write(
                self.style.WARNING(
                    "Save these generated passwords now; they are only shown once."
                )
            )
            for username, password in created_credentials:
                self.stdout.write(f"{username}: {password}")
        else:
            self.stdout.write("No new passwords generated; existing users were kept.")
