import requests
import time
import random
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BASE_URL = "http://localhost:8000"

def generate_traffic():
    endpoints = ["/", "/api/data", "/api/status"] 
    
    print("Starting traffic generation...")
    print("Press Ctrl+C to stop")
    
    request_count = 0
    
    try:
        while True:
            endpoint = random.choice(endpoints)
            
            if random.random() < 0.1:
                burst_count = random.randint(3, 10)
                for i in range(burst_count):
                    try:
                        response = requests.get(f"{BASE_URL}{endpoint}", timeout=10)
                        logger.info(f"Burst request {i+1}/{burst_count} to {endpoint}: {response.status_code}")
                        request_count += 1
                        time.sleep(0.1)
                    except Exception as e:
                        logger.error(f"Burst request failed: {e}")
            else:
                try:
                    response = requests.get(f"{BASE_URL}{endpoint}", timeout=10)
                    logger.info(f"Request to {endpoint}: {response.status_code}")
                    request_count += 1
                except Exception as e:
                    logger.error(f"Request failed: {e}")
            
            
            sleep_time = random.expovariate(1.0)  
            sleep_time = min(sleep_time, 3.0)  
            time.sleep(sleep_time)
            
            
            if request_count % 10 == 0:
                print(f"Generated {request_count} requests so far...")
            
    except KeyboardInterrupt:
        print(f"\nStopped. Total requests generated: {request_count}")

if __name__ == "__main__":
    generate_traffic()