import os
from datetime import timedelta
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone
from warehouse.models import Location, OccupancySnapshot, Pallet, Shuttle


DEMO_ACCOUNTS = [
    ("EVAL_ADMIN_USERNAME", "EVAL_ADMIN_PASSWORD", "admin"),
    ("EVAL_AUDITOR_USERNAME", "EVAL_AUDITOR_PASSWORD", "auditor"),
    ("EVAL_TECHNICIAN_USERNAME", "EVAL_TECHNICIAN_PASSWORD", "technician"),
]


class Command(BaseCommand):
    help = "Idempotently creates the 5x5 warehouse, seven-day sample history, shuttle, and evaluator-supplied demo accounts."

    def handle(self, *args, **options):
        credentials = []
        for username_key, password_key, role in DEMO_ACCOUNTS:
            username, password = os.getenv(username_key), os.getenv(password_key)
            if not username or not password:
                raise CommandError(
                    f"{username_key} and {password_key} must be set before running seed_demo."
                )
            if not 12 <= len(password) <= 128 or any(
                char.isspace() for char in password
            ):
                raise CommandError(
                    f"{password_key} must be 12-128 characters and contain no whitespace."
                )
            credentials.append((username, password, role))
        with transaction.atomic():
            for row in range(1, 6):
                for column in "ABCDE":
                    code = f"{column}{row}"
                    Location.objects.get_or_create(
                        code=code,
                        defaults={
                            "column": column,
                            "row": row,
                            "is_transfer_point": code == "A1",
                        },
                    )
            Shuttle.objects.update_or_create(
                identifier="SHUTTLE-01",
                defaults={"status": "Idle", "battery_percentage": 86},
            )
            User = get_user_model()
            for username, password, role in credentials:
                user, created = User.objects.get_or_create(username=username)
                user.is_active = True
                user.is_staff = role == "admin"
                user.set_password(password)
                user.save()
                user.profile.role = role
                user.profile.save(update_fields=["role"])

            seed_locations = [
                ("B1", "DEMO-1001", "BC-DEMO-1001", "Synthetic bolts", 240),
                ("C2", "DEMO-1002", "BC-DEMO-1002", "Synthetic valves", 36),
                ("E4", "DEMO-1003", "BC-DEMO-1003", "Synthetic filters", 72),
            ]
            for (
                location_code,
                pallet_number,
                barcode,
                product_name,
                quantity,
            ) in seed_locations:
                location = Location.objects.get(code=location_code)
                Pallet.objects.update_or_create(
                    pallet_number=pallet_number,
                    defaults={
                        "barcode": barcode,
                        "product_name": product_name,
                        "quantity": quantity,
                        "location": location,
                        "is_in_stock": True,
                        "unloaded_at": None,
                    },
                )
            current = Pallet.objects.filter(
                is_in_stock=True, location__is_transfer_point=False
            ).count()
            historic = [4, 6, 5, 8, 7, 5]
            today = timezone.localdate()
            for offset, occupied in zip(range(6, 0, -1), historic):
                OccupancySnapshot.objects.update_or_create(
                    date=today - timedelta(days=offset),
                    defaults={"occupied_count": occupied, "free_count": 24 - occupied},
                )
            OccupancySnapshot.objects.update_or_create(
                date=today,
                defaults={"occupied_count": current, "free_count": 24 - current},
            )
        self.stdout.write(
            self.style.SUCCESS(
                "Demo warehouse seeded or refreshed without deleting non-demo records."
            )
        )
