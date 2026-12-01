from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(
            name="Location",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("code", models.CharField(max_length=2, unique=True)),
                ("column", models.CharField(max_length=1)),
                ("row", models.PositiveSmallIntegerField()),
                ("is_transfer_point", models.BooleanField(default=False)),
            ],
            options={"ordering": ["row", "column"]},
        ),
        migrations.CreateModel(
            name="OccupancySnapshot",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("date", models.DateField(unique=True)),
                ("occupied_count", models.PositiveSmallIntegerField()),
                ("free_count", models.PositiveSmallIntegerField()),
            ],
            options={"ordering": ["date"]},
        ),
        migrations.CreateModel(
            name="Shuttle",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("identifier", models.CharField(max_length=80, unique=True)),
                ("status", models.CharField(default="Idle", max_length=40)),
                ("battery_percentage", models.PositiveSmallIntegerField(default=100)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
        ),
        migrations.CreateModel(
            name="UserProfile",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "role",
                    models.CharField(
                        choices=[
                            ("admin", "Admin"),
                            ("auditor", "Auditor"),
                            ("technician", "Technician"),
                        ],
                        default="technician",
                        max_length=20,
                    ),
                ),
                (
                    "user",
                    models.OneToOneField(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="profile",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
        ),
        migrations.CreateModel(
            name="Pallet",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("pallet_number", models.CharField(max_length=80, unique=True)),
                ("barcode", models.CharField(max_length=120, unique=True)),
                ("product_name", models.CharField(max_length=180)),
                ("quantity", models.PositiveIntegerField()),
                ("is_in_stock", models.BooleanField(default=True)),
                ("loaded_at", models.DateTimeField(auto_now_add=True)),
                ("unloaded_at", models.DateTimeField(blank=True, null=True)),
                (
                    "location",
                    models.OneToOneField(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="pallet",
                        to="warehouse.location",
                    ),
                ),
            ],
            options={"ordering": ["-loaded_at"]},
        ),
        migrations.CreateModel(
            name="AuditEvent",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("action", models.CharField(max_length=40)),
                ("pallet_number", models.CharField(blank=True, max_length=80)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                (
                    "actor",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
                (
                    "location",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        to="warehouse.location",
                    ),
                ),
            ],
            options={"ordering": ["-created_at"]},
        ),
    ]
