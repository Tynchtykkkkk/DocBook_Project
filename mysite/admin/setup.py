from .views import UserProfileAdmin, DoctorProfileAdmin, SlotAdmin, AppointmentAdmin, RefreshTokenAdmin
from fastapi import FastAPI
from sqladmin import Admin
from mysite.database.db import engine


def setup_admin(app: FastAPI):
    admin = Admin(app, engine)
    admin.add_view(UserProfileAdmin)
    admin.add_view(DoctorProfileAdmin)
    admin.add_view(SlotAdmin)
    admin.add_view(AppointmentAdmin)
    admin.add_view(RefreshTokenAdmin)