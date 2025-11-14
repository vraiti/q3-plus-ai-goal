# This script was primarily AI-generated.
import sys
import statistics

with open(sys.argv[1]) as f:
    data = [float(line.strip()) for line in f if line.strip()]

data.sort()

def percentile(data, p):
    k = (len(data) - 1) * p / 100
    f = int(k)
    c = f + 1
    if c >= len(data):
        return data[-1]
    return data[f] + (k - f) * (data[c] - data[f])

p50 = percentile(data, 50)
p75 = percentile(data, 75)
p90 = percentile(data, 90)
p99 = percentile(data, 99)
stdev = statistics.stdev(data)

print(f'p50:   {p50:.6f}')
print(f'p75:   {p75:.6f}')
print(f'p90:   {p90:.6f}')
print(f'p99:   {p99:.6f}')
print(f'stdev: {stdev:.6f}')
