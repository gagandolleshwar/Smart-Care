from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from jose import JWTError, jwt

from . import models, schemas, security
from .models import SessionLocal, engine

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# --- Doctor Authentication ---

@app.post("/doctors/register", response_model=schemas.User)
def register_doctor(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(models.Doctor).filter(models.Doctor.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    hashed_password = security.get_password_hash(user.password)
    db_user = models.Doctor(email=user.email, hashed_password=hashed_password, full_name=user.full_name)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@app.post("/doctors/login", response_model=schemas.Token)
def login_doctor(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.Doctor).filter(models.Doctor.email == form_data.username).first()
    if not user or not security.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = security.create_access_token(
        data={"sub": user.email}
    )
    return {"access_token": access_token, "token_type": "bearer"}

# --- Patient Authentication ---

@app.post("/patients/register", response_model=schemas.User)
def register_patient(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(models.Patient).filter(models.Patient.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    hashed_password = security.get_password_hash(user.password)
    db_user = models.Patient(email=user.email, hashed_password=hashed_password, full_name=user.full_name)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@app.post("/patients/login", response_model=schemas.Token)
def login_patient(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.Patient).filter(models.Patient.email == form_data.username).first()
    if not user or not security.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = security.create_access_token(
        data={"sub": user.email}
    )
    return {"access_token": access_token, "token_type": "bearer"}

# --- Doctor Availability Management ---

def get_current_doctor(db: Session = Depends(get_db), token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, security.SECRET_KEY, algorithms=[security.ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
        token_data = schemas.TokenData(email=email)
    except JWTError:
        raise credentials_exception
    user = db.query(models.Doctor).filter(models.Doctor.email == token_data.email).first()
    if user is None:
        raise credentials_exception
    return user

@app.post("/doctors/availability", response_model=schemas.Availability)
def create_availability(availability: schemas.AvailabilityCreate, db: Session = Depends(get_db), current_user: models.Doctor = Depends(get_current_doctor)):
    db_availability = models.Availability(**availability.dict(), doctor_id=current_user.id)
    db.add(db_availability)
    db.commit()
    db.refresh(db_availability)
    return db_availability

@app.get("/doctors/availability", response_model=list[schemas.Availability])
def read_availability(db: Session = Depends(get_db), current_user: models.Doctor = Depends(get_current_doctor)):
    return db.query(models.Availability).filter(models.Availability.doctor_id == current_user.id).all()

@app.delete("/doctors/availability/{availability_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_availability(availability_id: int, db: Session = Depends(get_db), current_user: models.Doctor = Depends(get_current_doctor)):
    db_availability = db.query(models.Availability).filter(models.Availability.id == availability_id, models.Availability.doctor_id == current_user.id).first()
    if db_availability is None:
        raise HTTPException(status_code=404, detail="Availability not found")
    db.delete(db_availability)
    db.commit()
    return


# --- Patient Appointment Booking ---

def get_current_patient(db: Session = Depends(get_db), token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, security.SECRET_KEY, algorithms=[security.ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
        token_data = schemas.TokenData(email=email)
    except JWTError:
        raise credentials_exception
    user = db.query(models.Patient).filter(models.Patient.email == token_data.email).first()
    if user is None:
        raise credentials_exception
    return user

@app.get("/availability", response_model=list[schemas.Availability])
def read_all_availability(db: Session = Depends(get_db)):
    return db.query(models.Availability).filter(models.Availability.is_booked == False).all()

@app.post("/appointments", response_model=schemas.Appointment)
def create_appointment(appointment: schemas.AppointmentCreate, db: Session = Depends(get_db), current_user: models.Patient = Depends(get_current_patient)):
    db_availability = db.query(models.Availability).filter(models.Availability.id == appointment.availability_id).first()
    if db_availability is None:
        raise HTTPException(status_code=404, detail="Availability not found")
    if db_availability.is_booked:
        raise HTTPException(status_code=400, detail="Availability already booked")

    db_appointment = models.Appointment(**appointment.dict(), patient_id=current_user.id)
    db_availability.is_booked = True
    db.add(db_appointment)
    db.commit()
    db.refresh(db_appointment)
    return db_appointment

@app.get("/appointments", response_model=list[schemas.Appointment])
def read_appointments(db: Session = Depends(get_db), current_user: models.Patient = Depends(get_current_patient)):
    return db.query(models.Appointment).filter(models.Appointment.patient_id == current_user.id).all()

@app.delete("/appointments/{appointment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_appointment(appointment_id: int, db: Session = Depends(get_db), current_user: models.Patient = Depends(get_current_patient)):
    db_appointment = db.query(models.Appointment).filter(models.Appointment.id == appointment_id, models.Appointment.patient_id == current_user.id).first()
    if db_appointment is None:
        raise HTTPException(status_code=404, detail="Appointment not found")

    db_availability = db.query(models.Availability).filter(models.Availability.id == db_appointment.availability_id).first()
    if db_availability:
        db_availability.is_booked = False

    db.delete(db_appointment)
    db.commit()
    return


from . import pathway_pipeline

@app.post("/run-pathway")
def run_pathway():
    pathway_pipeline.run_pathway_pipeline()
    return {"message": "Pathway pipeline finished."}

from . import seed

@app.post("/seed-db")
def seed_db():
    seed.seed_database()
    return {"message": "Database seeded successfully."}

@app.get("/")
def read_root():
    return {"Hello": "World"}
