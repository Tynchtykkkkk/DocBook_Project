from mysite.database.models import UserProfile, DoctorProfile, Slot, Appointment, RefreshToken
from sqladmin import ModelView


class UserProfileAdmin(ModelView, model=UserProfile):
    column_list = [UserProfile.id, UserProfile.first_name, UserProfile.last_name, UserProfile.username, UserProfile.user_role]


class DoctorProfileAdmin(ModelView, model=DoctorProfile):
    column_list = [DoctorProfile.id, DoctorProfile.user_id, DoctorProfile.specialization, DoctorProfile.experience_years]


class SlotAdmin(ModelView, model=Slot):
    column_list = [Slot.id, Slot.doctor_id, Slot.slot_datetime, Slot.is_booked]


class AppointmentAdmin(ModelView, model=Appointment):
    column_list = [Appointment.id, Appointment.patient_id, Appointment.slot_id, Appointment.created_date]


class RefreshTokenAdmin(ModelView, model=RefreshToken):
    column_list = [RefreshToken.id, RefreshToken.user_id, RefreshToken.created_date]