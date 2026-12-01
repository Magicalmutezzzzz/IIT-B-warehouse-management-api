from django.contrib.auth import get_user_model
from rest_framework import serializers
from .models import Location, Pallet, Shuttle, OccupancySnapshot


class PalletSerializer(serializers.ModelSerializer):
    location_code = serializers.CharField(source="location.code", read_only=True)

    class Meta:
        model = Pallet
        fields = [
            "id",
            "pallet_number",
            "barcode",
            "product_name",
            "quantity",
            "location_code",
            "is_in_stock",
            "loaded_at",
            "unloaded_at",
        ]


class LocationSerializer(serializers.ModelSerializer):
    pallet = PalletSerializer(read_only=True)

    class Meta:
        model = Location
        fields = ["code", "column", "row", "is_transfer_point", "pallet"]


class ShuttleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Shuttle
        fields = ["identifier", "status", "battery_percentage", "updated_at"]


class SnapshotSerializer(serializers.ModelSerializer):
    class Meta:
        model = OccupancySnapshot
        fields = ["date", "occupied_count", "free_count"]


class UserSerializer(serializers.ModelSerializer):
    role = serializers.CharField(source="profile.role", read_only=True)

    class Meta:
        model = get_user_model()
        fields = ["id", "username", "first_name", "last_name", "is_active", "role"]


class UserWriteSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150, required=False)
    first_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    last_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    role = serializers.ChoiceField(
        choices=[("auditor", "Auditor"), ("technician", "Technician")], required=False
    )
    password = serializers.CharField(
        min_length=12,
        max_length=128,
        write_only=True,
        required=False,
        trim_whitespace=False,
    )

    def validate_password(self, value):
        if any(char.isspace() for char in value):
            raise serializers.ValidationError("Password must not contain whitespace.")
        return value
