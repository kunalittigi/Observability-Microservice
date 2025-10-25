# Observability & Security Microservice

## Project Overview
This microservice collects system metrics (CPU and Memory), generates alerts when thresholds are exceeded, and exposes a secure API to view summary reports.

## Requirements
- Python 3.8+
- Packages:
  - Flask
  - bcrypt
  - psutil
- SQLite (comes with Python)

Install packages using:

```powershell
pip install Flask bcrypt psutil

How to Run
1. Start Metrics Collection

Open a PowerShell window in the project folder and run:

python metrics.py


This will continuously monitor CPU and Memory usage and store metrics and alerts in observability.db.

2. Start Flask Server

Open another PowerShell window in the same folder and run:

python app.py


This starts the API server.

3. Register User

Send a POST request to register a new user:

Invoke-RestMethod -Uri http://127.0.0.1:5000/register -Method POST -Body '{"username":"kunal","password":"Test123"}' -ContentType "application/json"

4. Login to Get Token

Send a POST request to login and receive a token:

Invoke-RestMethod -Uri http://127.0.0.1:5000/login -Method POST -Body '{"username":"kunal","password":"Test123"}' -ContentType "application/json"


Copy the "token" from the response.

5. Get Summary Report

Send a POST request to get the summary using your token:

Invoke-RestMethod -Uri http://127.0.0.1:5000/summary -Method POST -Body '{"token":"PASTE_YOUR_TOKEN_HERE"}' -ContentType "application/json"


Response includes:

Total alerts

Breakdown by CPU/Memory

Last 5 alert timestamps

Average of last 10 metrics

6. Screenshots

**Metrics Alerts:**

![Metrics Alerts](Metrics Screenshot.png)

**Summary JSON Response:**

![Summary Response](Summary Screenshot.png)

