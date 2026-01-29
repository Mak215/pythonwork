from datetime import datetime
from collections import defaultdict

# Inputs
input1 = ["cris", "peter", "gorge", "Hendry", "jatin", "cris", "Hendry", "Malik", "peter"]
input2 = ["11:30", "12:10", "14:00", "16:00", "10:40", "12:00", "15:40", "15:30", "16:00"]

# Step 1: Group times by employee
emp_times = defaultdict(list)
for name, time in zip(input1, input2):
    emp_times[name].append(datetime.strptime(time, "%H:%M"))

# Step 2: Check each employee for multiple entries within 1 hour
result = []
for name, times in emp_times.items():
    times.sort()
    for i in range(len(times) - 1):
        if (times[i+1] - times[i]).seconds <= 3600:
            result.append(name)
            break

print(result)
