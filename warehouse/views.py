from datetime import date
from django.contrib.auth import authenticate, get_user_model
from django.db import IntegrityError, transaction
from django.utils import timezone
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from .models import AuditEvent, Location, OccupancySnapshot, Pallet, Shuttle
from .permissions import IsAdmin, IsStockOperator, role_for
from .serializers import (
    LocationSerializer,
    PalletSerializer,
    ShuttleSerializer,
    SnapshotSerializer,
    UserSerializer,
    UserWriteSerializer,
)

STORAGE_CAPACITY = 24


def warehouse_counts():
    occupied = Pallet.objects.filter(
        is_in_stock=True, location__is_transfer_point=False
    ).count()
    return {
        "occupied": occupied,
        "free": STORAGE_CAPACITY - occupied,
        "capacity": STORAGE_CAPACITY,
    }


def refresh_today_snapshot():
    counts = warehouse_counts()
    OccupancySnapshot.objects.update_or_create(
        date=timezone.localdate(),
        defaults={"occupied_count": counts["occupied"], "free_count": counts["free"]},
    )


@api_view(["GET"])
@permission_classes([AllowAny])
def health(request):
    return Response({"status": "ok"})


@api_view(["POST"])
@permission_classes([AllowAny])
def login_view(request):
    username = request.data.get("username", "")
    password = request.data.get("password", "")
    user = authenticate(username=username, password=password)
    if not user or not user.is_active:
        return Response(
            {"detail": "Invalid username or password."},
            status=status.HTTP_401_UNAUTHORIZED,
        )
    token, _ = Token.objects.get_or_create(user=user)
    return Response({"token": token.key, "user": UserSerializer(user).data})


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def logout_view(request):
    Token.objects.filter(user=request.user).delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def me(request):
    return Response(UserSerializer(request.user).data)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def warehouse_map(request):
    locations = Location.objects.select_related("pallet").all()
    return Response(
        {
            "locations": LocationSerializer(locations, many=True).data,
            "counts": warehouse_counts(),
        }
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def pallets(request):
    return Response(
        PalletSerializer(
            Pallet.objects.filter(is_in_stock=True).select_related("location"),
            many=True,
        ).data
    )


@api_view(["POST"])
@permission_classes([IsStockOperator])
def load_pallet(request):
    required = ["pallet_number", "barcode", "product_name", "quantity", "destination"]
    missing = [field for field in required if request.data.get(field) in (None, "")]
    if missing:
        return Response(
            {"detail": f"Required fields: {', '.join(missing)}."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    try:
        quantity = int(request.data["quantity"])
        if quantity <= 0:
            raise ValueError
    except (TypeError, ValueError):
        return Response(
            {"detail": "Quantity must be a positive whole number."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    destination = str(request.data["destination"]).upper()
    try:
        with transaction.atomic():
            location = Location.objects.select_for_update().get(
                code=destination, is_transfer_point=False
            )
            if Pallet.objects.filter(location=location, is_in_stock=True).exists():
                return Response(
                    {"detail": f"Location {destination} is already occupied."},
                    status=status.HTTP_409_CONFLICT,
                )
            pallet = Pallet.objects.create(
                pallet_number=str(request.data["pallet_number"]).strip(),
                barcode=str(request.data["barcode"]).strip(),
                product_name=str(request.data["product_name"]).strip(),
                quantity=quantity,
                location=location,
                is_in_stock=True,
            )
            AuditEvent.objects.create(
                action="loaded",
                location=location,
                pallet_number=pallet.pallet_number,
                actor=request.user,
            )
            refresh_today_snapshot()
    except Location.DoesNotExist:
        return Response(
            {"detail": "Destination must be a free storage location, not A1."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    except IntegrityError:
        return Response(
            {"detail": "Pallet number, barcode, and destination must each be unique."},
            status=status.HTTP_409_CONFLICT,
        )
    return Response(
        {
            "detail": f"Pallet {pallet.pallet_number} loaded into {destination}.",
            "pallet": PalletSerializer(pallet).data,
        },
        status=status.HTTP_201_CREATED,
    )


@api_view(["POST"])
@permission_classes([IsStockOperator])
def unload_pallet(request):
    code = str(request.data.get("location", "")).upper()
    if not code:
        return Response(
            {"detail": "A storage location is required."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    try:
        with transaction.atomic():
            location = Location.objects.select_for_update().get(
                code=code, is_transfer_point=False
            )
            try:
                pallet = Pallet.objects.select_for_update().get(
                    location=location, is_in_stock=True
                )
            except Pallet.DoesNotExist:
                return Response(
                    {"detail": f"Location {code} is already free."},
                    status=status.HTTP_409_CONFLICT,
                )
            pallet.location = None
            pallet.is_in_stock = False
            pallet.unloaded_at = timezone.now()
            pallet.save(update_fields=["location", "is_in_stock", "unloaded_at"])
            AuditEvent.objects.create(
                action="unloaded",
                location=location,
                pallet_number=pallet.pallet_number,
                actor=request.user,
            )
            refresh_today_snapshot()
    except Location.DoesNotExist:
        return Response(
            {"detail": "Location must be a storage location."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    return Response(
        {
            "detail": f"Pallet {pallet.pallet_number} unloaded via A1 and removed from stock."
        }
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def shuttle(request):
    shuttle_record = Shuttle.objects.first()
    if not shuttle_record:
        return Response(
            {"detail": "Shuttle has not been seeded."},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )
    return Response(ShuttleSerializer(shuttle_record).data)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def dashboard(request):
    if role_for(request.user) not in {"admin", "auditor"}:
        return Response(
            {"detail": "Auditor dashboard access is required."},
            status=status.HTTP_403_FORBIDDEN,
        )
    refresh_today_snapshot()
    snapshots = OccupancySnapshot.objects.order_by("-date")[:7]
    snapshots = sorted(snapshots, key=lambda item: item.date)
    recent = AuditEvent.objects.select_related("location", "actor")[:8]
    return Response(
        {
            "counts": warehouse_counts(),
            "history": SnapshotSerializer(snapshots, many=True).data,
            "recent_activity": [
                {
                    "action": event.action,
                    "location": event.location.code if event.location else None,
                    "pallet_number": event.pallet_number,
                    "actor": event.actor.username if event.actor else "System",
                    "created_at": event.created_at,
                }
                for event in recent
            ],
        }
    )


@api_view(["GET", "POST"])
@permission_classes([IsAdmin])
def users(request):
    User = get_user_model()
    if request.method == "GET":
        return Response(
            UserSerializer(
                User.objects.select_related("profile").order_by("username"), many=True
            ).data
        )
    serializer = UserWriteSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    data = serializer.validated_data
    if not all(key in data for key in ("username", "password", "role")):
        return Response(
            {"detail": "Username, password, and a non-admin role are required."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    if User.objects.filter(username=data["username"]).exists():
        return Response(
            {"detail": "That username already exists."}, status=status.HTTP_409_CONFLICT
        )
    user = User.objects.create_user(
        username=data["username"],
        password=data["password"],
        first_name=data.get("first_name", ""),
        last_name=data.get("last_name", ""),
    )
    user.profile.role = data["role"]
    user.profile.save(update_fields=["role"])
    return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)


@api_view(["PATCH", "DELETE"])
@permission_classes([IsAdmin])
def user_detail(request, user_id):
    User = get_user_model()
    try:
        user = User.objects.select_related("profile").get(pk=user_id)
    except User.DoesNotExist:
        return Response({"detail": "User not found."}, status=status.HTTP_404_NOT_FOUND)
    if user == request.user:
        return Response(
            {"detail": "Administrators cannot remove or edit their own access here."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    if user.profile.role == "admin" or user.is_superuser:
        return Response(
            {"detail": "Admin accounts cannot be changed through this endpoint."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    if request.method == "DELETE":
        user.is_active = False
        user.save(update_fields=["is_active"])
        Token.objects.filter(user=user).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
    serializer = UserWriteSerializer(data=request.data, partial=True)
    serializer.is_valid(raise_exception=True)
    data = serializer.validated_data
    for field in ("username", "first_name", "last_name"):
        if field in data:
            setattr(user, field, data[field])
    if "password" in data:
        user.set_password(data["password"])
        Token.objects.filter(user=user).delete()
    try:
        user.save()
    except IntegrityError:
        return Response(
            {"detail": "That username already exists."}, status=status.HTTP_409_CONFLICT
        )
    if "role" in data:
        user.profile.role = data["role"]
        user.profile.save(update_fields=["role"])
    return Response(UserSerializer(user).data)
