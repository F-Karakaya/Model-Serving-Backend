import requests
import time
import json
import os
import random

# Configuration
BASE_URL = "http://localhost:8000/api/v1"
SUBMIT_URL = f"{BASE_URL}/batch/submit"
STATUS_URL = f"{BASE_URL}/batch/status"
OUTPUT_FILE = os.path.join("outputs", "batch_results.json")

def generate_batch_payload(size=20):
    return {
        "inputs": [[random.random() for _ in range(4)] for _ in range(size)]
    }

def main():
    print("--- Starting Batch Client ---")
    
    # 1. Submit Job
    payload = generate_batch_payload(size=50)
    print(f"Submitting batch job with {len(payload['inputs'])} items...")
    
    try:
        resp = requests.post(SUBMIT_URL, json=payload)
        resp.raise_for_status()
        data = resp.json()
        job_id = data["job_id"]
        print(f"Job submitted. ID: {job_id}")
    except Exception as e:
        print(f"Failed to submit job: {e}")
        return

    # 2. Poll Status
    print("Polling for results...")
    while True:
        try:
            status_resp = requests.get(f"{STATUS_URL}/{job_id}")
            status_data = status_resp.json()
            status = status_data["status"]
            
            print(f"Status: {status}")
            
            if status == "COMPLETED":
                # Save results
                os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
                with open(OUTPUT_FILE, "w") as f:
                    json.dump(status_data, f, indent=2)
                print(f"Job completed. Results saved to {OUTPUT_FILE}")
                break
            
            elif status == "FAILED":
                print("Job failed.")
                break
            
            time.sleep(1)
            
        except Exception as e:
            print(f"Polling error: {e}")
            break

if __name__ == "__main__":
    main()
