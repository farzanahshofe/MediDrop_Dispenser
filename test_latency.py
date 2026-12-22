import requests
import time
import base64
import statistics

URL = "http://127.0.0.1:5000/verify_face"
TEST_IMAGE = "static/patient_data/patient_images/intan.jpg"
ITERATIONS = 50

def run_latency_test():
    print(f"Starting Latency Test ({ITERATIONS} requests)...")

    # 1. Prepare the image
    with open(TEST_IMAGE, "rb") as f:
        img_bytes = f.read()
        b64_string = "data:image/jpeg;base64," + base64.b64encode(img_bytes).decode('utf-8')

    payload = {"image": b64_string}
    headers = {"Content-Type": "application/json"}

    response_times = []

    # 2. Loop requests
    for i in range(ITERATIONS):
        start_time = time.time()
        try:
            requests.post(URL, json=payload, headers=headers)
            end_time = time.time()

            duration = end_time - start_time
            response_times.append(duration)
            print(f"Request {i+1}: duration {duration:.4f}s")

        except Exception as e:
            print(f"Request {i+1} failed: {e}")

    # 3. Calculate statistics
    avg_time = statistics.mean(response_times)
    min_time = min(response_times)
    max_time = max(response_times)

    print("\n" + "="*30)
    print("LATENCY RESULTS")
    print("="*30)
    print(f"Total Requests: {ITERATIONS}")
    print(f"Average Time: {avg_time:.4f} seconds")
    print(f"Fastest Time: {min_time:.4f} seconds")
    print(f"Slowest Time: {max_time:.4f} seconds")
    print("="*30)

if __name__ == "__main__":
    run_latency_test()
