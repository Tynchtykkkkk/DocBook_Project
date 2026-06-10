from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional

from mysite.database.db import get_db
from mysite.database.models import DoctorProfile, Slot, UserProfile
from mysite.database.schema import DoctorProfileInputSchema, DoctorProfileOutSchema, SlotInputSchema, SlotOutSchema
from mysite.api.auth import get_current_user, require_role

doctors_router = APIRouter(prefix='/doctors', tags=['Doctors'])


@doctors_router.post("/profile", response_model=DoctorProfileOutSchema)
def create_profile(
    data: DoctorProfileInputSchema,
    db: Session = Depends(get_db),
    current_user: UserProfile = Depends(require_role("doctor"))
):
    if db.query(DoctorProfile).filter(DoctorProfile.user_id == current_user.id).first():
        raise HTTPException(status_code=400, detail="Профиль уже существует")
    doctor = DoctorProfile(user_id=current_user.id, **data.dict())
    db.add(doctor)
    db.commit()
    db.refresh(doctor)
    return doctor


@doctors_router.get("/", response_model=List[DoctorProfileOutSchema])
def list_doctors(specialization: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(DoctorProfile)
    if specialization:
        query = query.filter(DoctorProfile.specialization.ilike(f"%{specialization}%"))
    return query.all()


@doctors_router.get("/{doctor_id}/slots", response_model=List[SlotOutSchema])
def get_slots(doctor_id: int, db: Session = Depends(get_db)):
    doctor = db.query(DoctorProfile).filter(DoctorProfile.id == doctor_id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="Врач не найден")
    return db.query(Slot).filter(Slot.doctor_id == doctor_id, Slot.is_booked == False).all()


@doctors_router.post("/{doctor_id}/slots", response_model=SlotOutSchema)
def create_slot(
    data: SlotInputSchema,
    db: Session = Depends(get_db),
    current_user: UserProfile = Depends(require_role("doctor"))
):
    doctor = db.query(DoctorProfile).filter(DoctorProfile.user_id == current_user.id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="Сначала создайте профиль врача")
    slot = Slot(doctor_id=doctor.id, slot_datetime=data.slot_datetime)
    db.add(slot)
    db.commit()
    db.refresh(slot)
    return slot

@doctors_router.delete("/profile")
async def delete_profile(
    db: Session = Depends(get_db),
    current_user: UserProfile = Depends(require_role("doctor"))
):
    doctor = db.query(DoctorProfile).filter(DoctorProfile.user_id == current_user.id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="Профиль табылган жок")
    db.delete(doctor)
    db.commit()
    return {"message": "Профиль өчүрүлдү"}


@doctors_router.delete("/slots/{slot_id}")
async def delete_slot(
    slot_id: int,
    db: Session = Depends(get_db),
    current_user: UserProfile = Depends(require_role("doctor"))
):
    doctor = db.query(DoctorProfile).filter(DoctorProfile.user_id == current_user.id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="Профиль табылган жок")

    slot = db.query(Slot).filter(Slot.id == slot_id, Slot.doctor_id == doctor.id).first()
    if not slot:
        raise HTTPException(status_code=404, detail="Слот табылган жок")
    if slot.is_booked:
        raise HTTPException(status_code=400, detail="Забронированный слотту өчүрүүгө болбойт")

    db.delete(slot)
    db.commit()
    return {"message": "Слот өчүрүлдү"}