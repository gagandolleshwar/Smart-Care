from .models import SessionLocal, Doctor, Patient, Availability, Appointment
from .security import get_password_hash
from datetime import datetime, timedelta

def seed_database():
    db = SessionLocal()

    try:
        # Clear existing data
        db.query(Appointment).delete()
        db.query(Availability).delete()
        db.query(Doctor).delete()
        db.query(Patient).delete()
        db.commit()

        # Create doctors
        doctor1_pwd = get_password_hash("doctor1password")
        doctor1 = Doctor(email="doctor1@test.com", hashed_password=doctor1_pwd, full_name="Dr. Alice Smith")

        doctor2_pwd = get_password_hash("doctor2password")
        doctor2 = Doctor(email="doctor2@test.com", hashed_password=doctor2_pwd, full_name="Dr. Bob Johnson")

        db.add(doctor1)
        db.add(doctor2)
        db.commit()
        db.refresh(doctor1)
        db.refresh(doctor2)


        # Create patients
        patient1_pwd = get_password_hash("patient1password")
        patient1 = Patient(email="patient1@test.com", hashed_password=patient1_pwd, full_name="Charlie Brown")

        patient2_pwd = get_password_hash("patient2password")
        patient2 = Patient(email="patient2@test.com", hashed_password=patient2_pwd, full_name="Diana Prince")

        db.add(patient1)
        db.add(patient2)
        db.commit()

        # Create availability for doctors
        now = datetime.now()
        availability1 = Availability(doctor_id=doctor1.id, start_time=now + timedelta(hours=1), end_time=now + timedelta(hours=2))
        availability2 = Availability(doctor_id=doctor1.id, start_time=now + timedelta(hours=2), end_time=now + timedelta(hours=3))
        availability3 = Availability(doctor_id=doctor2.id, start_time=now + timedelta(days=1, hours=9), end_time=now + timedelta(days=1, hours=10))
        availability4 = Availability(doctor_id=doctor2.id, start_time=now + timedelta(days=1, hours=10), end_time=now + timedelta(days=1, hours=11))

        db.add(availability1)
        db.add(availability2)
        db.add(availability3)
        db.add(availability4)
        db.commit()

        print("Database seeded successfully!")
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
