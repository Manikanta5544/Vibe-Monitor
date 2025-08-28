# FastAPI Vibe Monitor Assignment

Monitoring setup with FastAPI, Prometheus, and Grafana, jeager

## Requirements

1. **Simple dummy service in Python using FastAPI with one endpoint**
2. **Run Prometheus + Grafana Locally (Docker Compose)**
3. **Simulate some traffic to your service**
4. **Show in Grafana: Metrics like request count and latency**
5. **Logs from the service**
6. **Atleast one trace of a request**


## Quick Start

1. **Start services:**
   ```bash
   docker-compose up --build
   ```

2. **Generate traffic:**
   ```bash
   python traffic.py
   ```

3. **Access dashboards:**
   - FastAPI: http://localhost:8000
   - Grafana: http://localhost:3000 
   - Prometheus: http://localhost:9090
   

## Architecture Overview

   FastAPI ---> Metrics ---> Prometheus ---> Grafana
         Logs --> Console
         Traces --> Jaeger

## Contact
   For any queries contact me at
      kasanimanikanta6@gmail.com