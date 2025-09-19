"""
Patient Journey Analytics - Database Schema
Creates SQLite database with tables for patient journey tracking
"""

import sqlite3
import os
from datetime import datetime, timedelta
import random

def create_database_schema(db_path="patient_journey.db"):
    """
    Create SQLite database with patient journey tables
    
    Args:
        db_path (str): Path to SQLite database file
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create admissions table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS admissions (
            admission_id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id VARCHAR(20) NOT NULL,
            admission_date DATE NOT NULL,
            department VARCHAR(50) NOT NULL,
            admission_type VARCHAR(30) NOT NULL,
            age INTEGER,
            gender VARCHAR(10),
            severity_score INTEGER CHECK(severity_score BETWEEN 1 AND 10),
            length_of_stay REAL,
            discharge_disposition VARCHAR(50),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create diagnoses table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS diagnoses (
            diagnosis_id INTEGER PRIMARY KEY AUTOINCREMENT,
            admission_id INTEGER NOT NULL,
            diagnosis_date DATE NOT NULL,
            primary_diagnosis VARCHAR(100) NOT NULL,
            secondary_diagnosis VARCHAR(100),
            diagnosis_code VARCHAR(20),
            confidence_score REAL CHECK(confidence_score BETWEEN 0 AND 1),
            diagnosis_type VARCHAR(20),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (admission_id) REFERENCES admissions (admission_id)
        )
    ''')
    
    # Create prescriptions table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS prescriptions (
            prescription_id INTEGER PRIMARY KEY AUTOINCREMENT,
            diagnosis_id INTEGER NOT NULL,
            prescription_date DATE NOT NULL,
            medication_name VARCHAR(100) NOT NULL,
            dosage VARCHAR(50) NOT NULL,
            frequency VARCHAR(30) NOT NULL,
            duration_days INTEGER NOT NULL,
            medication_category VARCHAR(50),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (diagnosis_id) REFERENCES diagnoses (diagnosis_id)
        )
    ''')
    
    # Create followups table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS followups (
            followup_id INTEGER PRIMARY KEY AUTOINCREMENT,
            prescription_id INTEGER NOT NULL,
            followup_date DATE NOT NULL,
            followup_type VARCHAR(30) NOT NULL,
            outcome VARCHAR(50) NOT NULL,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (prescription_id) REFERENCES prescriptions (prescription_id)
        )
    ''')
    
    # Create indexes for better query performance
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_admissions_patient_id ON admissions(patient_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_admissions_date ON admissions(admission_date)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_diagnoses_admission_id ON diagnoses(admission_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_prescriptions_diagnosis_id ON prescriptions(diagnosis_id)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_followups_prescription_id ON followups(prescription_id)')
    
    conn.commit()
    conn.close()
    print(f"Database schema created successfully at {db_path}")

def generate_sample_data(db_path="patient_journey.db", num_patients=1000):
    """
    Generate realistic sample data for patient journey analysis
    
    Args:
        db_path (str): Path to SQLite database file
        num_patients (int): Number of patients to generate
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Sample data lists
    departments = ['Emergency', 'Cardiology', 'Neurology', 'Oncology', 'Orthopedics', 
                   'Pediatrics', 'Internal Medicine', 'Surgery', 'Psychiatry', 'Dermatology']
    
    admission_types = ['Emergency', 'Scheduled', 'Transfer', 'Observation']
    
    diagnoses = [
        ('Hypertension', 'I10', 0.95),
        ('Diabetes Type 2', 'E11', 0.92),
        ('Pneumonia', 'J18', 0.88),
        ('Myocardial Infarction', 'I21', 0.98),
        ('Stroke', 'I63', 0.96),
        ('Fracture', 'S72', 0.94),
        ('Depression', 'F32', 0.85),
        ('Asthma', 'J45', 0.90),
        ('Migraine', 'G43', 0.87),
        ('Gastritis', 'K29', 0.89)
    ]
    
    medications = [
        ('Lisinopril', '10mg', 'Once daily', 30),
        ('Metformin', '500mg', 'Twice daily', 90),
        ('Amoxicillin', '500mg', 'Three times daily', 7),
        ('Aspirin', '81mg', 'Once daily', 30),
        ('Atorvastatin', '20mg', 'Once daily', 30),
        ('Sertraline', '50mg', 'Once daily', 60),
        ('Albuterol', '90mcg', 'As needed', 30),
        ('Sumatriptan', '50mg', 'As needed', 10),
        ('Omeprazole', '20mg', 'Once daily', 30),
        ('Ibuprofen', '400mg', 'Three times daily', 7)
    ]
    
    followup_types = ['Phone Call', 'In-Person Visit', 'Video Call', 'Email Check-in']
    outcomes = ['Improved', 'Stable', 'Worsened', 'No Change', 'Discontinued Treatment']
    
    # Generate data
    base_date = datetime.now() - timedelta(days=365)
    
    for patient_id in range(1, num_patients + 1):
        # Generate admission
        admission_date = base_date + timedelta(days=random.randint(0, 300))
        department = random.choice(departments)
        admission_type = random.choice(admission_types)
        severity_score = random.randint(1, 10)
        
        cursor.execute('''
            INSERT INTO admissions (patient_id, admission_date, department, admission_type, severity_score)
            VALUES (?, ?, ?, ?, ?)
        ''', (patient_id, admission_date.strftime('%Y-%m-%d'), department, admission_type, severity_score))
        
        admission_id = cursor.lastrowid
        
        # 85% of admissions get a diagnosis
        if random.random() < 0.85:
            diagnosis_date = admission_date + timedelta(days=random.randint(0, 3))
            primary_diagnosis, diagnosis_code, base_confidence = random.choice(diagnoses)
            confidence_score = base_confidence + random.uniform(-0.1, 0.05)
            confidence_score = max(0, min(1, confidence_score))
            
            secondary_diagnosis = random.choice(diagnoses)[0] if random.random() < 0.3 else None
            
            cursor.execute('''
                INSERT INTO diagnoses (admission_id, diagnosis_date, primary_diagnosis, 
                                     secondary_diagnosis, diagnosis_code, confidence_score)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (admission_id, diagnosis_date.strftime('%Y-%m-%d'), primary_diagnosis, 
                  secondary_diagnosis, diagnosis_code, confidence_score))
            
            diagnosis_id = cursor.lastrowid
            
            # 75% of diagnoses get a prescription
            if random.random() < 0.75:
                prescription_date = diagnosis_date + timedelta(days=random.randint(0, 2))
                medication_name, dosage, frequency, duration_days = random.choice(medications)
                
                cursor.execute('''
                    INSERT INTO prescriptions (diagnosis_id, prescription_date, medication_name, 
                                             dosage, frequency, duration_days)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (diagnosis_id, prescription_date.strftime('%Y-%m-%d'), medication_name, 
                      dosage, frequency, duration_days))
                
                prescription_id = cursor.lastrowid
                
                # 60% of prescriptions get a follow-up
                if random.random() < 0.60:
                    followup_date = prescription_date + timedelta(days=random.randint(7, 30))
                    followup_type = random.choice(followup_types)
                    outcome = random.choice(outcomes)
                    notes = f"Patient reported {outcome.lower()} condition" if random.random() < 0.7 else None
                    
                    cursor.execute('''
                        INSERT INTO followups (prescription_id, followup_date, followup_type, 
                                             outcome, notes)
                        VALUES (?, ?, ?, ?, ?)
                    ''', (prescription_id, followup_date.strftime('%Y-%m-%d'), followup_type, 
                          outcome, notes))
    
    conn.commit()
    conn.close()
    print(f"Generated sample data for {num_patients} patients")

if __name__ == "__main__":
    # Create database and populate with sample data
    create_database_schema()
    generate_sample_data()
