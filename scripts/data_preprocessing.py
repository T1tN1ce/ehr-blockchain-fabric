#!/usr/bin/env python3
"""
MIMIC-IV Data Preprocessing Script
Extracts, cleans, and formats MIMIC-IV data for blockchain upload
"""

import pandas as pd
import json
import hashlib
from datetime import datetime
from pathlib import Path

def load_mimic_data(mimic_path="../../data/mimic-iv-3.1"):
    """
    Load MIMIC-IV tables
    
    Note: Requires MIMIC-IV access from PhysioNet
    https://physionet.org/content/mimiciv/
    """
    print("Loading MIMIC-IV data...")
    
    # Load core tables
    patients = pd.read_csv(f"{mimic_path}/hosp/patients.csv.gz")
    admissions = pd.read_csv(f"{mimic_path}/hosp/admissions.csv.gz")
    
    # Optional: Load additional tables
    # diagnoses = pd.read_csv(f"{mimic_path}/hosp/diagnoses_icd.csv.gz")
    # labevents = pd.read_csv(f"{mimic_path}/hosp/labevents.csv.gz")
    
    print(f"  Patients: {len(patients)}")
    print(f"  Admissions: {len(admissions)}")
    
    return patients, admissions


def sample_data(patients, admissions, n_patients=100):
    """
    Sample a subset of patients and their admissions
    
    Args:
        patients: Patient DataFrame
        admissions: Admissions DataFrame
        n_patients: Number of patients to sample
    
    Returns:
        Sampled DataFrames
    """
    print(f"\nSampling {n_patients} patients...")
    
    # Sample patients
    sampled_patients = patients.sample(n=n_patients, random_state=42)
    patient_ids = sampled_patients['subject_id'].tolist()
    
    # Get their admissions
    sampled_admissions = admissions[admissions['subject_id'].isin(patient_ids)]
    
    print(f"  Selected {len(sampled_patients)} patients")
    print(f"  Total admissions: {len(sampled_admissions)}")
    
    return sampled_patients, sampled_admissions


def convert_to_blockchain_records(admissions):
    """
    Convert MIMIC-IV admissions to blockchain-ready JSON format
    
    Args:
        admissions: Admissions DataFrame
    
    Returns:
        List of blockchain records
    """
    print("\nConverting to blockchain format...")
    
    records = []
    
    for idx, row in admissions.iterrows():
        # Create record data
        data = {
            "subject_id": int(row['subject_id']),
            "hadm_id": int(row['hadm_id']),
            "admittime": str(row['admittime']),
            "dischtime": str(row['dischtime']) if pd.notna(row['dischtime']) else None,
            "admission_type": str(row['admission_type']),
            "admission_location": str(row['admission_location']),
            "discharge_location": str(row['discharge_location']) if pd.notna(row['discharge_location']) else None,
            "insurance": str(row['insurance']),
            "language": str(row['language']) if pd.notna(row['language']) else 'ENGLISH',
            "marital_status": str(row['marital_status']) if pd.notna(row['marital_status']) else 'UNKNOWN',
            "race": str(row['race']) if pd.notna(row['race']) else 'UNKNOWN'
        }
        
        # Serialize data
        data_json = json.dumps(data, sort_keys=True)
        
        # Compute hash
        data_hash = hashlib.sha256(data_json.encode()).hexdigest()
        
        # Create blockchain record
        record = {
            "recordId": f"REC_{int(row['hadm_id']):09d}",
            "patientId": f"P{int(row['subject_id']):09d}",
            "hadmId": f"H{int(row['hadm_id']):09d}",
            "recordType": "admission",
            "timestamp": str(row['admittime']),
            "data": data_json,
            "dataHash": data_hash,
            "ipfsHash": "",  # Empty for on-chain storage
            "accessControl": "role:doctor AND department:emergency"  # Default policy
        }
        
        records.append(record)
    
    print(f"  Converted {len(records)} records")
    return records


def save_records(records, output_file="../../data/blockchain_records.json"):
    """Save records to JSON file"""
    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(records, f, indent=2)
    
    print(f"\n✅ Saved {len(records)} records to: {output_file}")


def main():
    """Main preprocessing pipeline"""
    print("=" * 70)
    print("  MIMIC-IV Data Preprocessing for Blockchain")
    print("=" * 70)
    print()
    
    # Configuration
    MIMIC_PATH = "../../data/mimic-iv-3.1"
    N_PATIENTS = 100  # Sample size
    OUTPUT_FILE = "../../data/blockchain_records.json"
    
    # Check if MIMIC-IV data exists
    if not Path(MIMIC_PATH).exists():
        print("❌ Error: MIMIC-IV data not found!")
        print()
        print("To obtain MIMIC-IV access:")
        print("1. Complete CITI training: https://physionet.org/about/citi-course/")
        print("2. Sign Data Use Agreement")
        print("3. Download MIMIC-IV v3.1: https://physionet.org/content/mimiciv/")
        print(f"4. Place data in: {MIMIC_PATH}")
        return
    
    # Load data
    patients, admissions = load_mimic_data(MIMIC_PATH)
    
    # Sample data
    sampled_patients, sampled_admissions = sample_data(patients, admissions, N_PATIENTS)
    
    # Convert to blockchain format
    blockchain_records = convert_to_blockchain_records(sampled_admissions)
    
    # Save output
    save_records(blockchain_records, OUTPUT_FILE)
    
    print("\n✅ Preprocessing complete!")
    print(f"\nNext steps:")
    print(f"1. Review records: {OUTPUT_FILE}")
    print(f"2. Upload to blockchain: python scripts/import_mimic.py")
    print(f"3. Run performance tests: python scripts/performance_test.py")


if __name__ == "__main__":
    main()
