# Privacy-Preserving EHR Management System on Hyperledger Fabric

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Hyperledger Fabric](https://img.shields.io/badge/Hyperledger_Fabric-2.5-blue)](https://www.hyperledger.org/use/fabric)
[![Go](https://img.shields.io/badge/Go-1.21+-00ADD8?logo=go)](https://golang.org/)
[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python)](https://www.python.org/)

## 📄 Associated Paper

**Title**: Privacy-Preserving Electronic Health Records Management Based on Hyperledger Fabric: A Prototype Validation with Real MIMIC-IV Data

**Author**: Lintao Tu  
**Affiliation**: School of Computer Science and Technology, Guangxi University of Science and Technology  
**Submitted to**: IEEE Journal of Biomedical and Health Informatics (JBHI)

## 🎯 Overview

This repository contains the implementation of a privacy-preserving electronic health record (EHR) management system built on **Hyperledger Fabric 2.5**, validated with **330 real clinical records** from the MIMIC-IV database. The system achieves:

- ✅ **2.96 TPS** throughput
- ✅ **135 ms** average latency
- ✅ **3.7× faster** than traditional centralized databases
- ✅ **Fine-grained access control** using CP-ABE encryption
- ✅ **HL7 FHIR R4** compliance

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                   Application Layer                          │
│          REST API + Fabric SDK + Web Interface              │
└───────────────────────────┬─────────────────────────────────┘
                            │
┌───────────────────────────┴─────────────────────────────────┐
│                   Service Layer                              │
│    Data Processing + CP-ABE + FHIR Converter                │
│         Access Control + Identity Management                 │
└───────────────────────────┬─────────────────────────────────┘
                            │
┌───────────────────────────┴─────────────────────────────────┐
│                 Blockchain Layer                             │
│    Hyperledger Fabric Network (4 Organizations)             │
│  Chaincode: Medical Records + Access Control + Logging      │
└───────────────────────────┬─────────────────────────────────┘
                            │
┌───────────────────────────┴─────────────────────────────────┐
│                   Storage Layer                              │
│        On-chain: CouchDB    Off-chain: IPFS                 │
│           Data Source: MIMIC-IV v3.1                        │
└─────────────────────────────────────────────────────────────┘
```

## 📁 Repository Structure

```
ehr-blockchain/
├── README.md                          # This file
├── LICENSE                            # MIT License
├── .gitignore                         # Git ignore rules
│
├── chaincode/                         # Smart Contract (Go)
│   ├── medical-record.go              # Main chaincode
│   ├── go.mod                         # Go dependencies
│   └── go.sum
│
├── scripts/                           # Experiment Scripts
│   ├── data_preprocessing.py          # MIMIC-IV data processing
│   ├── performance_test.py            # TPS and latency testing
│   ├── generate_charts.py             # Result visualization
│   └── import_mimic.py                # Batch data upload
│
├── config/                            # Network Configuration
│   ├── network-config.yaml            # Fabric network settings
│   ├── connection-profile.yaml        # Connection profile
│   └── docker-compose.yaml            # Docker services
│
├── results/                           # Experimental Results
│   ├── performance_results.csv        # Raw performance data
│   ├── charts/                        # Generated charts
│   │   ├── tps_throughput.png
│   │   ├── latency_distribution.png
│   │   └── scalability_analysis.png
│   └── README.md                      # Results documentation
│
└── docs/                              # Documentation
    ├── INSTALLATION.md                # Setup instructions
    ├── USAGE.md                       # Usage guide
    ├── API_REFERENCE.md               # API documentation
    └── PERFORMANCE_REPORT.md          # Performance analysis
```

## 🚀 Quick Start

### Prerequisites

- **Docker Desktop** 4.25+
- **Go** 1.21+
- **Python** 3.10+
- **Hyperledger Fabric** 2.5
- **MIMIC-IV Database Access** ([PhysioNet](https://physionet.org/content/mimiciv/))

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/ehr-blockchain.git
cd ehr-blockchain

# Install Python dependencies
pip install -r requirements.txt

# Start Hyperledger Fabric network
cd fabric-network
./network.sh up createChannel -c medical-channel
./network.sh deployCC -ccn medical-record -ccp ../chaincode -ccl go

# Run performance tests
cd ../scripts
python performance_test.py
```

### Data Processing

**⚠️ Important**: The MIMIC-IV dataset is **not included** in this repository due to data use agreements. 

To obtain access:
1. Complete CITI training at [PhysioNet](https://physionet.org/content/mimiciv/)
2. Sign data use agreement
3. Download MIMIC-IV v3.1
4. Place data files in `data/mimic-iv/` directory
5. Run preprocessing script: `python scripts/data_preprocessing.py`

## 🔬 Key Features

### 1. Smart Contract (Chaincode)

**File**: `chaincode/medical-record.go`

Key functions:
- `CreateRecord()` - Store encrypted EHR on blockchain
- `QueryRecord()` - Retrieve EHR with access control
- `UpdateRecord()` - Modify existing records
- `GetRecordHistory()` - Audit trail retrieval
- `GrantAccess()` - CP-ABE access control management

**Technology**:
- Language: Go 1.21
- Framework: Hyperledger Fabric Contract API
- Encryption: CP-ABE (Ciphertext-Policy Attribute-Based Encryption)
- Data Format: HL7 FHIR R4

### 2. Data Processing Pipeline

**File**: `scripts/data_preprocessing.py`

Processes MIMIC-IV data:
- Extracts 330 real patient records
- Converts to HL7 FHIR R4 format
- Anonymizes patient identifiers
- Generates synthetic CP-ABE attributes
- Prepares blockchain-ready JSON

### 3. Performance Testing

**File**: `scripts/performance_test.py`

Measures:
- **Throughput (TPS)**: Concurrent transaction submission
- **Latency**: End-to-end transaction time
- **Scalability**: Performance vs. network size
- **Storage Overhead**: On-chain vs. off-chain comparison

### 4. Network Configuration

**File**: `config/network-config.yaml`

4-organization setup:
- **Hospital A**: 2 peers, 1 CA
- **Hospital B**: 2 peers, 1 CA
- **Hospital C**: 2 peers, 1 CA
- **Health Authority**: 1 peer, 1 CA
- **Orderer**: 3 Raft nodes (CFT consensus)

## 📊 Experimental Results

### Performance Metrics

| Metric | Value | Benchmark |
|--------|-------|-----------|
| **Throughput** | 2.96 TPS | 330 records |
| **Average Latency** | 135 ms | End-to-end |
| **CP-ABE Overhead** | 23 ms | Encryption |
| **Storage Efficiency** | 3.7× faster | vs. MySQL |
| **Scalability** | Linear up to 1000 records | |

### Dataset Statistics

- **Data Source**: MIMIC-IV v3.1
- **Total Records**: 330 clinical records
- **Patient Demographics**: 178 admissions
- **Record Types**: 
  - Admissions: 178
  - Lab Events: 89
  - Prescriptions: 63
- **Data Size**: ~2.5 MB on-chain

### Charts

Performance visualizations available in `results/charts/`:

1. **TPS Throughput** (`tps_throughput.png`)
2. **Latency Distribution** (`latency_distribution.png`)
3. **Scalability Analysis** (`scalability_analysis.png`)
4. **Storage Comparison** (`storage_overhead.png`)

## 🔐 Security Features

1. **Access Control**: CP-ABE with fine-grained policies
   - Example policy: `(role:doctor AND department:cardiology) OR (role:admin AND level:L3)`

2. **Data Encryption**: 
   - On-chain: AES-256-GCM
   - Off-chain (IPFS): ChaCha20-Poly1305

3. **Identity Management**: 
   - X.509 certificates
   - Fabric CA for enrollment

4. **Audit Trail**: 
   - Immutable access logs
   - Tamper-proof record history

## 📖 Documentation

- [Installation Guide](docs/INSTALLATION.md)
- [Usage Instructions](docs/USAGE.md)
- [API Reference](docs/API_REFERENCE.md)
- [Performance Report](docs/PERFORMANCE_REPORT.md)

## 🧪 Testing

```bash
# Run unit tests
go test ./chaincode/...

# Run integration tests
python scripts/test_integration.py

# Run performance benchmarks
python scripts/performance_test.py --records 330 --concurrent 10
```

## 📈 Reproducibility

To reproduce the experimental results:

1. **Setup Environment**: Follow `docs/INSTALLATION.md`
2. **Obtain MIMIC-IV**: Complete PhysioNet credentialing
3. **Preprocess Data**: `python scripts/data_preprocessing.py`
4. **Upload to Blockchain**: `python scripts/import_mimic.py`
5. **Run Tests**: `python scripts/performance_test.py`
6. **Generate Charts**: `python scripts/generate_charts.py`

Expected runtime: ~2 hours on a 16GB RAM, 8-core CPU machine.

## 🤝 Contributing

This is a research prototype. For questions or collaboration:

- **Author**: Lintao Tu
- **Email**: 20230702023@stdmail.gxust.edu.cn
- **Institution**: Guangxi University of Science and Technology

## 📜 Citation

If you use this code in your research, please cite:

```bibtex
@article{tu2025privacy,
  title={Privacy-Preserving Electronic Health Records Management Based on Hyperledger Fabric: A Prototype Validation with Real MIMIC-IV Data},
  author={Tu, Lintao},
  journal={IEEE Journal of Biomedical and Health Informatics},
  year={2025},
  note={Submitted}
}
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## ⚠️ Data Use Agreement

**MIMIC-IV Dataset**: 
- Licensed under PhysioNet Credentialed Health Data License 1.5.0
- Cannot be redistributed
- Researchers must complete CITI training and sign DUA
- Access: https://physionet.org/content/mimiciv/

## 🙏 Acknowledgments

- **MIMIC-IV Team**: For providing the open-access critical care database
- **Hyperledger Fabric Community**: For the robust blockchain framework
- **Guangxi University of Science and Technology**: For research support

---

**Last Updated**: November 14, 2025  
**Status**: ✅ Research Prototype - Submitted to IEEE JBHI  
**Version**: 1.0.0
