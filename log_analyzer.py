from collections import Counter

# This program reads a log file, counts log levels, and finds the most common error messages.

with open("sample.log", "r") as file:
    lines = file.readlines()

log_levels = Counter()
error_messages = Counter()

for line in lines:
    line = line.strip()  # remove spaces and newlines
    if "INFO" in line:
        log_levels["INFO"] += 1
    elif "WARN" in line:
        log_levels["WARN"] += 1
    elif "ERROR" in line:
        log_levels["ERROR"] += 1
        message = line.split("ERROR", 1)[1].strip()
        error_messages[message] += 1

print("Log Level Counts:")
for level, count in log_levels.items():
    print(f"  {level}: {count}")

print("\nTop 5 Most Frequent Error Messages:")
for msg, count in error_messages.most_common(5):
    print(f"  {msg} ({count} times)")
