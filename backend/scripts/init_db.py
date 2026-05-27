"""
Database Initialization Script
Creates all tables and seeds initial data
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.database import engine, Base, SessionLocal
from app.models import User, Session, Patient, Vitals, TriageResult, Appointment, Prescription, TokenAssignment
from app.core.security import hash_password
from app.core.constants import UserRole, PatientType, PatientStatus
from datetime import datetime, date


def create_tables():
    """Create all database tables"""
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("✅ Tables created successfully")


def seed_sample_data():
    """Seed database with sample data"""
    db = SessionLocal()
    
    try:
        print("\nSeeding sample data...")
        
        # Check if data already exists
        existing_users = db.query(User).count()
        if existing_users > 0:
            print(f"⚠️  Database already contains {existing_users} users. Skipping seed data.")
            return
        
        # Create Admin User
        admin = User(
            username="admin",
            email="admin@aastha.hospital",
            phone="+91-9876543210",
            password_hash=hash_password("Admin@123"),
            role=UserRole.ADMIN,
            full_name="System Administrator",
            is_active=True
        )
        db.add(admin)
        print("✅ Created admin user")
        
        # Create Sample Doctor
        doctor = User(
            username="dr.sharma",
            email="sharma@aastha.hospital",
            phone="+91-9876543211",
            password_hash=hash_password("Doctor@123"),
            role=UserRole.DOCTOR,
            full_name="Dr. Rajesh Sharma",
            is_active=True
        )
        db.add(doctor)
        print("✅ Created doctor user")
        
        # Create Sample Nurse
        nurse = User(
            username="nurse.priya",
            email="priya@aastha.hospital",
            phone="+91-9876543212",
            password_hash=hash_password("Nurse@123"),
            role=UserRole.NURSE,
            full_name="Priya Patel",
            is_active=True
        )
        db.add(nurse)
        print("✅ Created nurse user")
        
        # Create Sample Staff
        staff = User(
            username="staff.raj",
            email="raj@aastha.hospital",
            phone="+91-9876543213",
            password_hash=hash_password("Staff@123"),
            role=UserRole.STAFF,
            full_name="Raj Kumar",
            is_active=True
        )
        db.add(staff)
        print("✅ Created staff user")
        
        # Create Sample Patient User
        patient_user = User(
            username="patient001",
            email="patient@example.com",
            phone="+91-9876543214",
            password_hash=hash_password("Patient@123"),
            role=UserRole.PATIENT,
            full_name="Amit Kumar",
            emergency_contact="+91-9876543215",
            is_active=True
        )
        db.add(patient_user)
        print("✅ Created patient user")
        
        # Commit users first to get IDs
        db.commit()
        db.refresh(admin)
        db.refresh(doctor)
        db.refresh(nurse)
        db.refresh(patient_user)
        
        # Create Sample Patient Record
        patient = Patient(
            user_id=patient_user.id,
            patient_type=PatientType.EXISTING,
            status=PatientStatus.REGISTERED,
            symptoms="Routine checkup",
            is_vip=False
        )
        db.add(patient)
        db.commit()
        db.refresh(patient)
        print("✅ Created patient record")
        
        # Create Sample Vitals
        vitals = Vitals(
            patient_id=patient.id,
            recorded_by=nurse.id,
            spo2=98.0,
            heart_rate=72,
            bp_systolic=120,
            bp_diastolic=80,
            temperature=98.6,
            respiratory_rate=16,
            source="NURSE",
            notes="Normal vitals"
        )
        db.add(vitals)
        print("✅ Created sample vitals")
        
        # Commit all changes
        db.commit()
        
        print("\n✅ Sample data seeded successfully!")
        print("\n📋 Default Credentials:")
        print("=" * 50)
        print("Admin    : admin / Admin@123")
        print("Doctor   : dr.sharma / Doctor@123")
        print("Nurse    : nurse.priya / Nurse@123")
        print("Staff    : staff.raj / Staff@123")
        print("Patient  : patient001 / Patient@123")
        print("=" * 50)
        
    except Exception as e:
        print(f"❌ Error seeding data: {str(e)}")
        db.rollback()
        raise
    finally:
        db.close()


def main():
    """Main initialization function"""
    print("=" * 60)
    print("Aastha Hospitals - Database Initialization")
    print("=" * 60)
    
    try:
        create_tables()
        seed_sample_data()
        
        print("\n" + "=" * 60)
        print("✅ Database initialization completed successfully!")
        print("=" * 60)
        print("\n🚀 You can now start the application:")
        print("   cd backend")
        print("   python -m uvicorn app.main:app --reload")
        print("\n📚 API Documentation will be available at:")
        print("   http://localhost:8000/docs")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ Initialization failed: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()

# Made with Bob
