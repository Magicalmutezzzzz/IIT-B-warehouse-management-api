from django.contrib import admin
from .models import (
    AuditEvent,
    Location,
    OccupancySnapshot,
    Pallet,
    Shuttle,
    UserProfile,
)

admin.site.register(
    [AuditEvent, Location, OccupancySnapshot, Pallet, Shuttle, UserProfile]
)
