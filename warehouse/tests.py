from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient
from .models import Location, Shuttle


class WarehouseWorkflowTests(TestCase):
    def setUp(self):
        self.location = Location.objects.create(code="B1", column="B", row=1)
        Location.objects.create(code="A1", column="A", row=1, is_transfer_point=True)
        Shuttle.objects.create(
            identifier="SHUTTLE-01", status="Idle", battery_percentage=86
        )
        User = get_user_model()
        self.technician = User.objects.create_user("tech", password="test-password-123")
        self.technician.profile.role = "technician"
        self.technician.profile.save()
        self.auditor = User.objects.create_user("audit", password="test-password-123")
        self.auditor.profile.role = "auditor"
        self.auditor.profile.save()
        self.client = APIClient()

    def test_technician_loads_and_unloads_pallet(self):
        self.client.force_authenticate(self.technician)
        loaded = self.client.post(
            "/api/operations/load/",
            {
                "pallet_number": "TEST-1",
                "barcode": "BAR-TEST-1",
                "product_name": "Test item",
                "quantity": 5,
                "destination": "B1",
            },
            format="json",
        )
        self.assertEqual(loaded.status_code, 201)
        self.assertEqual(
            self.client.get("/api/warehouse/").data["counts"]["occupied"], 1
        )
        unloaded = self.client.post(
            "/api/operations/unload/", {"location": "B1"}, format="json"
        )
        self.assertEqual(unloaded.status_code, 200)
        self.assertEqual(self.client.get("/api/warehouse/").data["counts"]["free"], 24)

    def test_role_boundaries_are_enforced_by_api(self):
        self.client.force_authenticate(self.technician)
        self.assertEqual(self.client.get("/api/dashboard/").status_code, 403)
        self.client.force_authenticate(self.auditor)
        self.assertEqual(
            self.client.post(
                "/api/operations/load/",
                {
                    "pallet_number": "TEST-2",
                    "barcode": "BAR-TEST-2",
                    "product_name": "Test item",
                    "quantity": 5,
                    "destination": "B1",
                },
                format="json",
            ).status_code,
            403,
        )
        self.assertEqual(self.client.get("/api/dashboard/").status_code, 200)
