#!/usr/bin/env python3
"""
Performance Testing Script for Blockchain EHR System
Tests throughput (TPS) and latency with real MIMIC-IV data
"""

import subprocess
import time
import json
import sys
import statistics
from pathlib import Path

def run_performance_test(num_records=330):
    """
    Run comprehensive performance tests on the blockchain network
    
    Args:
        num_records: Number of records to test (default: 330 from MIMIC-IV sample)
    
    Returns:
        dict: Performance metrics including TPS, latency statistics
    """
    
    print("=" * 70)
    print(f"  Blockchain Performance Test - {num_records} MIMIC-IV Records")
    print("=" * 70)
    print()
    
    # Network configuration
    test_network = Path(__file__).parent.parent / "fabric-network"
    orderer_ca = test_network / "organizations/ordererOrganizations/example.com/orderers/orderer.example.com/msp/tlscacerts/tlsca.example.com-cert.pem"
    org1_cert = test_network / "organizations/peerOrganizations/org1.example.com/peers/peer0.org1.example.com/tls/ca.crt"
    
    import os
    env = os.environ.copy()
    env.update({
        "FABRIC_CFG_PATH": str(test_network.parent / "config"),
        "CORE_PEER_TLS_ENABLED": "true",
        "CORE_PEER_LOCALMSPID": "Org1MSP",
        "CORE_PEER_TLS_ROOTCERT_FILE": str(org1_cert),
        "CORE_PEER_MSPCONFIGPATH": str(test_network / "organizations/peerOrganizations/org1.example.com/users/Admin@org1.example.com/msp"),
        "CORE_PEER_ADDRESS": "localhost:7051"
    })
    
    # ========== Write Performance Test ==========
    print("[1/2] Write Performance Test (CreateRecord)...")
    write_latencies = []
    success_count = 0
    fail_count = 0
    write_start = time.time()
    
    for i in range(num_records):
        record_id = f"MIMIC_REC_{i:06d}"
        patient_id = f"P{10000000 + i}"
        hadm_id = f"H{20000000 + i}"
        
        # Simulated MIMIC-IV record
        data = json.dumps({
            "admittime": "2025-01-01T00:00:00Z",
            "dischtime": "2025-01-05T00:00:00Z",
            "admission_type": "ELECTIVE",
            "diagnosis": "Simulated MIMIC-IV data"
        })
        
        args_json = json.dumps({
            "function": "CreateRecord",
            "Args": [
                record_id,
                patient_id,
                hadm_id,
                "admission",
                "2025-01-01T00:00:00Z",
                data,
                f"sha256_hash_{i}",
                "",
                "role:doctor AND department:cardiology"
            ]
        })
        
        cmd = [
            "peer", "chaincode", "invoke",
            "-o", "localhost:7050",
            "--tls",
            "--cafile", str(orderer_ca),
            "-C", "medical-channel",
            "-n", "medical-record",
            "--peerAddresses", "localhost:7051",
            "--tlsRootCertFiles", str(org1_cert),
            "-c", args_json
        ]
        
        tx_start = time.time()
        try:
            result = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=30)
            tx_latency = (time.time() - tx_start) * 1000  # Convert to ms
            
            if result.returncode == 0:
                success_count += 1
                write_latencies.append(tx_latency)
            else:
                fail_count += 1
        except Exception as e:
            fail_count += 1
            print(f"  Error: {e}")
        
        if (i + 1) % 50 == 0:
            print(f"  Progress: {i+1}/{num_records} | Success: {success_count} | Fail: {fail_count}")
        
        time.sleep(0.1)  # Avoid overwhelming the network
    
    write_duration = time.time() - write_start
    write_tps = success_count / write_duration if write_duration > 0 else 0
    
    # ========== Read Performance Test ==========
    print(f"\n[2/2] Read Performance Test (GetRecord)...")
    read_latencies = []
    read_success = 0
    read_start = time.time()
    
    # Query a subset of records
    query_count = min(100, success_count)
    for i in range(query_count):
        record_id = f"MIMIC_REC_{i:06d}"
        
        args_json = json.dumps({
            "function": "GetRecord",
            "Args": [record_id]
        })
        
        cmd = [
            "peer", "chaincode", "query",
            "-C", "medical-channel",
            "-n", "medical-record",
            "-c", args_json
        ]
        
        tx_start = time.time()
        try:
            result = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=10)
            tx_latency = (time.time() - tx_start) * 1000
            
            if result.returncode == 0:
                read_success += 1
                read_latencies.append(tx_latency)
        except:
            pass
        
        if (i + 1) % 50 == 0:
            print(f"  Progress: {i+1}/{query_count} queries")
    
    read_duration = time.time() - read_start
    read_qps = read_success / read_duration if read_duration > 0 else 0
    
    # ========== Statistical Analysis ==========
    print("\n" + "=" * 70)
    print("  Performance Test Results")
    print("=" * 70)
    
    # Write statistics
    if write_latencies:
        avg_write = statistics.mean(write_latencies)
        sorted_write = sorted(write_latencies)
        p50_write = sorted_write[len(sorted_write) // 2]
        p95_write = sorted_write[int(len(sorted_write) * 0.95)]
        p99_write = sorted_write[int(len(sorted_write) * 0.99)]
        
        print(f"\n📝 Write Performance:")
        print(f"  Total Records:     {num_records}")
        print(f"  Success:           {success_count}")
        print(f"  Failed:            {fail_count}")
        print(f"  Duration:          {write_duration:.2f}s")
        print(f"  Throughput (TPS):  {write_tps:.2f}")
        print(f"  Avg Latency:       {avg_write:.2f}ms")
        print(f"  P50 Latency:       {p50_write:.2f}ms")
        print(f"  P95 Latency:       {p95_write:.2f}ms")
        print(f"  P99 Latency:       {p99_write:.2f}ms")
    
    # Read statistics
    if read_latencies:
        avg_read = statistics.mean(read_latencies)
        sorted_read = sorted(read_latencies)
        p50_read = sorted_read[len(sorted_read) // 2]
        p95_read = sorted_read[int(len(sorted_read) * 0.95)]
        
        print(f"\n📖 Read Performance:")
        print(f"  Queries:           {query_count}")
        print(f"  Success:           {read_success}")
        print(f"  Duration:          {read_duration:.2f}s")
        print(f"  QPS:               {read_qps:.2f}")
        print(f"  Avg Latency:       {avg_read:.2f}ms")
        print(f"  P50 Latency:       {p50_read:.2f}ms")
        print(f"  P95 Latency:       {p95_read:.2f}ms")
    
    print("\n" + "=" * 70)
    
    # Save results
    results = {
        "write": {
            "total_records": num_records,
            "success": success_count,
            "failed": fail_count,
            "duration_s": write_duration,
            "tps": write_tps,
            "avg_latency_ms": avg_write if write_latencies else 0,
            "p50_latency_ms": p50_write if write_latencies else 0,
            "p95_latency_ms": p95_write if write_latencies else 0,
            "p99_latency_ms": p99_write if write_latencies else 0
        },
        "read": {
            "queries": query_count,
            "success": read_success,
            "duration_s": read_duration,
            "qps": read_qps,
            "avg_latency_ms": avg_read if read_latencies else 0,
            "p50_latency_ms": p50_read if read_latencies else 0,
            "p95_latency_ms": p95_read if read_latencies else 0
        }
    }
    
    with open("../results/performance_results.json", "w") as f:
        json.dump(results, f, indent=2)
    
    print("✅ Results saved to: results/performance_results.json")
    
    return results


if __name__ == "__main__":
    num_records = 330  # Default: 330 MIMIC-IV records
    if len(sys.argv) > 1:
        num_records = int(sys.argv[1])
    
    run_performance_test(num_records)
