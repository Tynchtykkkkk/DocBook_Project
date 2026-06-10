from fastapi import FastAPI
from mysite.api import auth, doctors, appointments
from mysite.admin.setup import setup_admin
import uvicorn

docbook_app = FastAPI(title='Tyky_DocBook')

docbook_app.include_router(auth.auth_router)
docbook_app.include_router(doctors.doctors_router)
docbook_app.include_router(appointments.appointments_router)

setup_admin(docbook_app)

if __name__ == '__main__':
    uvicorn.run(docbook_app, host='127.0.0.1', port=8000)