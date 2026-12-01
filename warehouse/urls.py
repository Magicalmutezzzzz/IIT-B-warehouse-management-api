from django.urls import path
from . import views

urlpatterns = [
    path("health/", views.health),
    path("api/auth/login/", views.login_view),
    path("api/auth/logout/", views.logout_view),
    path("api/auth/me/", views.me),
    path("api/warehouse/", views.warehouse_map),
    path("api/pallets/", views.pallets),
    path("api/operations/load/", views.load_pallet),
    path("api/operations/unload/", views.unload_pallet),
    path("api/shuttle/", views.shuttle),
    path("api/dashboard/", views.dashboard),
    path("api/users/", views.users),
    path("api/users/<int:user_id>/", views.user_detail),
]
