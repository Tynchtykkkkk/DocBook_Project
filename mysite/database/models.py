from .db import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, String, Enum, DateTime, ForeignKey, Text, Boolean
from typing import Optional, List
from enum import Enum as PyEnum
from datetime import datetime


class RoleChoices(str, PyEnum):
    patient = 'patient'
    doctor = 'doctor'


class SpecializationChoices(str, PyEnum):
    therapist = 'therapist'
    surgeon = 'surgeon'
    cardiologist = 'cardiologist'
    neurologist = 'neurologist'
    pediatrician = 'pediatrician'
    dentist = 'dentist'


class UserProfile(Base):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    first_name: Mapped[str] = mapped_column(String(30))
    last_name: Mapped[str] = mapped_column(String(50))
    username: Mapped[str] = mapped_column(String, unique=True)
    email: Mapped[str] = mapped_column(String, unique=True)
    password: Mapped[str] = mapped_column(String)
    phone_number: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    user_role: Mapped[RoleChoices] = mapped_column(Enum(RoleChoices), default=RoleChoices.patient)
    register_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    doctor_profile: Mapped[Optional['DoctorProfile']] = relationship('DoctorProfile', back_populates='user',
                                                                      uselist=False, cascade='all, delete-orphan')

    appointments: Mapped[List['Appointment']] = relationship('Appointment', back_populates='patient',
                                                             cascade='all, delete-orphan')

    user_tokens: Mapped[List['RefreshToken']] = relationship('RefreshToken', back_populates='token_user',
                                                             cascade='all, delete-orphan')

    def __repr__(self):
        return f'{self.first_name} {self.last_name}'


class RefreshToken(Base):
    __tablename__ = 'refresh_token'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    token: Mapped[str] = mapped_column(String)
    created_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    token_user: Mapped['UserProfile'] = relationship('UserProfile', back_populates='user_tokens')


class DoctorProfile(Base):
    __tablename__ = 'doctor_profile'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'), unique=True)
    specialization: Mapped[SpecializationChoices] = mapped_column(Enum(SpecializationChoices))
    bio: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    experience_years: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    user: Mapped['UserProfile'] = relationship('UserProfile', back_populates='doctor_profile')

    slots: Mapped[List['Slot']] = relationship('Slot', back_populates='doctor', cascade='all, delete-orphan')

    def __repr__(self):
        return f'Dr. {self.user.last_name} — {self.specialization}'


class Slot(Base):
    __tablename__ = 'slot'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    doctor_id: Mapped[int] = mapped_column(ForeignKey('doctor_profile.id'))
    slot_datetime: Mapped[datetime] = mapped_column(DateTime)
    is_booked: Mapped[bool] = mapped_column(Boolean, default=False)

    doctor: Mapped['DoctorProfile'] = relationship('DoctorProfile', back_populates='slots')

    appointment: Mapped[Optional['Appointment']] = relationship('Appointment', back_populates='slot', uselist=False)

    def __repr__(self):
        return f'Slot {self.slot_datetime} — {"booked" if self.is_booked else "free"}'


class Appointment(Base):
    __tablename__ = 'appointment'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    slot_id: Mapped[int] = mapped_column(ForeignKey('slot.id'), unique=True)
    created_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    patient: Mapped['UserProfile'] = relationship('UserProfile', back_populates='appointments')

    slot: Mapped['Slot'] = relationship('Slot', back_populates='appointment')

    def __repr__(self):
        return f'Appointment #{self.id}'