from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from mysite.database.db import get_db
from mysite.database.models import DoctorProfile, Slot, Appointment, UserProfile
from mysite.database.schema import AppointmentInputSchema, AppointmentOutSchema
from mysite.api.auth import get_current_user, require_role

appointments_router = APIRouter(tags=['Appointments'])


@appointments_router.post("/slots/{slot_id}/book", response_model=AppointmentOutSchema)
def book_slot(
    slot_id: int,
    db: Session = Depends(get_db),
    current_user: UserProfile = Depends(require_role("patient"))
):
    slot = db.query(Slot).filter(Slot.id == slot_id).first()
    if not slot:
        raise HTTPException(status_code=404, detail="Слот не найден")
    if slot.is_booked:
        raise HTTPException(status_code=400, detail="Слот уже занят")
    slot.is_booked = True
    appointment = Appointment(patient_id=current_user.id, slot_id=slot.id)
    db.add(appointment)
    db.commit()
    db.refresh(appointment)
    return appointment


@appointments_router.get("/my/appointments", response_model=List[AppointmentOutSchema])
def my_appointments(
    db: Session = Depends(get_db),
    current_user: UserProfile = Depends(require_role("patient"))
):
    return db.query(Appointment).filter(Appointment.patient_id == current_user.id).all()


@appointments_router.get("/my/schedule", response_model=List[AppointmentOutSchema])
def my_schedule(
    db: Session = Depends(get_db),
    current_user: UserProfile = Depends(require_role("doctor"))
):
    doctor = db.query(DoctorProfile).filter(DoctorProfile.user_id == current_user.id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="Профиль врача не найден")
    slots = db.query(Slot).filter(Slot.doctor_id == doctor.id, Slot.is_booked == True).all()
    return [slot.appointment for slot in slots if slot.appointment]


@appointments_router.delete("/appointments/{appointment_id}")
def cancel_appointment(
    appointment_id: int,
    db: Session = Depends(get_db),
    current_user: UserProfile = Depends(get_current_user)
):
    appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not appointment:
        raise HTTPException(status_code=404, detail="Запись не найдена")
    if appointment.patient_id != current_user.id:
        raise HTTPException(status_code=403, detail="Нет доступа")
    appointment.slot.is_booked = False
    db.delete(appointment)
    db.commit()
    return {"message": "Запись отменена"}