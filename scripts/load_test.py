import requests
import time
import csv
import os
import concurrent.futures
import random
import statistics

# Configuration
API_URL = "http://localhost:8000/api/v1/predict"
OUTPUT_FILE = os.path.join("outputs", "latency_metrics.csv")
TOTAL_REQUESTS = 100
CONCURRENCY = 10

def send_request(request_id):
    """Sends a single request and returns latency metrics."""
    payload = {
        "input_data": [random.random() for _ in range(4)],
        "model_type": "resnet50"
    }
    start = time.perf_counter()
    try:
        resp = requests.post(API_URL, json=payload, timeout=5)
        resp.raise_for_status()
        latency = (time.perf_counter() - start) * 1000 # ms
        return {"id": request_id, "status": "success", "latency_ms": latency}
    except Exception as e:
        return {"id": request_id, "status": "error", "latency_ms": 0}

def main():
    print(f"--- Starting Load Test (N={TOTAL_REQUESTS}, C={CONCURRENCY}) ---")
    
    results = []
    start_time = time.perf_counter()
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=CONCURRENCY) as executor:
        futures = [executor.submit(send_request, i) for i in range(TOTAL_REQUESTS)]
        
        for future in concurrent.futures.as_completed(futures):
            results.append(future.result())
            if len(results) % 10 == 0:
                print(f"Processed {len(results)}/{TOTAL_REQUESTS} requests...")

    total_duration = time.perf_counter() - start_time
    throughput = len(results) / total_duration

    success_latencies = [r["latency_ms"] for r in results if r["status"] == "success"]
    
    if success_latencies:
        avg_lat = statistics.mean(success_latencies)
        p95_lat = statistics.quantiles(success_latencies, n=20)[18] # 95th percentile approximately
        p99_lat = statistics.quantiles(success_latencies, n=100)[98] if len(success_latencies) >= 100 else p95_lat
    else:
        avg_lat, p95_lat, p99_lat = 0, 0, 0

    print("\n--- Load Test Results ---")
    print(f"Total Duration: {total_duration:.2f}s")
    print(f"Throughput: {throughput:.2f} req/s")
    print(f"Avg Latency: {avg_lat:.2f} ms")
    print(f"P95 Latency: {p95_lat:.2f} ms")

    # Save to CSV
    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
    with open(OUTPUT_FILE, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["request_id", "status", "latency_ms", "timestamp"])
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        for res in results:
            writer.writerow([res["id"], res["status"], f"{res['latency_ms']:.2f}", timestamp])
            
    print(f"Metrics saved to {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
