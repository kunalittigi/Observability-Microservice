import psutil
import time
import sqlite3

# Database setup
conn = sqlite3.connect("observability.db")
cursor = conn.cursor()

# Create tables if they don't exist
cursor.execute("""
CREATE TABLE IF NOT EXISTS metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    cpu REAL,
    memory REAL,
    timestamp REAL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS alerts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    type TEXT,
    value REAL,
    timestamp REAL
)
""")
conn.commit()

CPU_THRESHOLD = 80  # %
MEM_THRESHOLD = 75  # %

try:
    while True:
        cpu = psutil.cpu_percent(interval=1)
        mem = psutil.virtual_memory().percent
        timestamp = time.time()

        # Store metrics in DB
        cursor.execute("INSERT INTO metrics (cpu, memory, timestamp) VALUES (?, ?, ?)", (cpu, mem, timestamp))
        conn.commit()

        # Check for alerts
        if cpu > CPU_THRESHOLD:
            cursor.execute("INSERT INTO alerts (type, value, timestamp) VALUES (?, ?, ?)", ("CPU", cpu, timestamp))
            conn.commit()
            print(f"ALERT! CPU usage high: {cpu}%")

        if mem > MEM_THRESHOLD:
            cursor.execute("INSERT INTO alerts (type, value, timestamp) VALUES (?, ?, ?)", ("Memory", mem, timestamp))
            conn.commit()
            print(f"ALERT! Memory usage high: {mem}%")

        # Print current usage
        print(f"CPU: {cpu}% | Memory: {mem}%")

        time.sleep(2)  # wait 2 seconds before next reading

except KeyboardInterrupt:
    print("Monitoring stopped by user.")
    conn.close()
