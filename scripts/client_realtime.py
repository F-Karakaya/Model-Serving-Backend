import requests
import json
import random
import os
import time

# Configuration
API_URL = "http://localhost:8000/api/v1/predict"
OUTPUT_FILE = os.path.join("outputs", "realtime_responses.json")

def generate_dummy_request():
    """Generates a random input vector and model selection."""
    return {
        "input_data": [random.random() for _ in range(4)],
        "model_type": random.choice(["resnet50", "mobilenet"])
    }

def main():
    print(f"--- Starting Real-Time Client against {API_URL} ---")
    
    responses = []
    
    # Send 5 sequential requests
    for i in range(5):
        payload = generate_dummy_request()
        start = time.time()
        
        try:
            print(f"Sending request {i+1}...")
            response = requests.post(API_URL, json=payload)
            response.raise_for_status()
            data = response.json()
            
            # Add client-side metadata
            data["client_latency_ms"] = (time.time() - start) * 1000
            responses.append(data)
            print(f"Response {i+1}: {data['prediction_label']} ({data['confidence']:.2f})")
            
        except requests.exceptions.ConnectionError:
            print("Error: Could not connect to server. Is it running?")
            break
        except Exception as e:
            print(f"Error: {e}")

    # Ensure output directory exists
    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
    
    # Save results
    with open(OUTPUT_FILE, "w") as f:
        json.dump(responses, f, indent=2)
    
    print(f"Saved {len(responses)} responses to {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
