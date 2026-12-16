#the creation of the variables

import numpy as np 
import matplotlib.pyplot as plt 
from collections import deque 


duration_of_simulation = 90 #90 minutes
service_time= 0.16 #~10 seconds
service_sec= 10
fast_pass= 0.25
standard_price=1
price_fast_pass= 3.5
N_students= 1500
N_reps= 500
service_shape= 4 #instead of using the exponential I saw that using gamma is more accurate
seed= 45 #we settle a sort of baseline for it to be reproductible accross the 3 scenarios
#core function 

def make_students(rng):
    seg= rng.choice(3, size= N_students, p=[13*30/1500, 24*30/1500, 13*30/1500 ]) #the probability of students into differents time blocks (12:oo - 12:30 = 26%, 12:30- 13:00 = 48%, 13:00 - 13:30 = 26%)
    starts= np.array([0,30,60])[seg]
    arr= np.sort (starts + rng.uniform(0,30, N_students)) #arrival times of students sorted
    fast= np.zeros(N_students, bool) #starts with everyone having the standard plan 
    fast[rng.choice(N_students, int(N_students*fast_pass), replace= False)]= True #it assigns randomly the fast pass to the standard students
    svc= rng.gamma(service_shape, service_time/service_shape, N_students)
    return arr, fast, svc


def simulate( arr, fast, svc, counters, pooled, flexible): #there are 3 counters but 1 queue (we assume everyone here has the standard pass to compare later on)
    n=len(arr)
    key= np.zeros(n, int) if pooled else np.where(fast, 0,1) #0 it's for fast pass and 1 for standard
    allowed_line= {'A': [0], "F": [0,1] if flexible else [0], "S": [1] } # allows the students to go to their respective lines --> and I added the flexible for scenario 3 
    queues= [deque(), deque()] #two waiting lines for fast pass and standard
    busy = [0]*len(counters)
    wait = np.full(n, np.nan); finish = np.full(n, np.nan)             
    t, nxt, done= 0,0,0
    while done < n:                                                    # Keep going until all n students are served
        while nxt < n and arr[nxt] <= t:                               # Add all students who have arrived by time t
            queues[key[nxt]].append(nxt); nxt += 1
        for c, typ in enumerate(counters):                             # Check each counter c and its type typ
            if busy[c] <= t:                                           # Counter is free at time t
                for q in allowed_line[typ]:                                 # Check allowed queues in priority order
                    if queues[q]:                                      # If someone is waiting in queue q
                        j = queues[q].popleft()                        
                        wait[j] = t - arr[j]                           # Wait = start of service minus arrival time
                        busy[c] = finish[j] = t + svc[j]               # Counter and student finish at t + service time
                        done += 1                                      # Count one more student started/finished
                        break                                          
        cand = [b for b in busy if b > t]                              
        if nxt < n: cand.append(arr[nxt])                              # Next future student arrival time
        t = min(cand) if cand else t                                   # Jump clock t to the very next event
    return wait, finish


def baseline(arr, fast, svc):   # no pass, 3 counters, one shared queue
    return simulate(arr, fast, svc, counters="AAA", pooled=True,  flexible=False)

def scenario1(arr, fast, svc):  # 2 fast / 1 standard (rigid)
    return simulate(arr, fast, svc, counters="FFS", pooled=False, flexible=False)

def scenario2(arr, fast, svc):  # 1 fast / 2 standard (rigid)
    return simulate(arr, fast, svc, counters="FSS", pooled=False, flexible=False)

def scenario3(arr, fast, svc):  # 2 fast / 1 standard, fast counters help standard when free
    return simulate(arr, fast, svc, counters="FFS", pooled=False, flexible=True)

names   = ["Baseline (no pass)", "S1: 2 fast / 1 std", "S2: 1 fast / 2 std", "S3: 2 fast flexible"]
runners = [baseline, scenario1, scenario2, scenario3]


def metrics(wait, finish, fast, pooled):
    ok = finish <= duration_of_simulation                                           # True if student finished by 13:30 (90 min)
    price = np.where(fast, price_fast_pass, standard_price)                      # Price per student based on Fast/Standard
    if pooled: price = np.full(len(fast), standard_price)                   # Baseline has no Fast Pass, so everyone pays 1 EUR
    return dict(
        wait_fast=wait[fast].mean(), wait_std=wait[~fast].mean(), wait_all=wait.mean(),       
        p90_fast=np.percentile(wait[fast], 90), p90_std=np.percentile(wait[~fast], 90),          
        served=ok.sum(), revenue=price[ok].sum(), last_finish=finish.max(),                    # Served, revenue, end time
    )



#baseline --> the actual case no fast pass
rng = np.random.default_rng(seed)                                      
results_base = []                                                      
curve_base = []                                                        
pool_base = {"fast": [], "std": []}                                    # Stores individual waits for first 50 runs

for rep in range(N_reps):                                              # Repeat across 500 simulated days
    arr, fast, svc = make_students(rng)                                # Generate one day of 1,500 students
    w, f = simulate(arr, fast, svc, counters=["A", "A", "A"], pooled=True, flexible=False)  # 3 shared counters, 1 queue
    results_base.append(metrics(w, f, fast, pooled=True))              # Compute and save metrics for this day
    bins = np.minimum(arr.astype(int), service_time-1)                     # Arrival minute bucket (0 to 89)
    bins = np.minimum(arr.astype(int), 90 - 1)                         # Arrival minute bucket (0 to 89)
    curve_base.append([w[(bins == m) & fast].mean() if ((bins == m) & fast).any() else np.nan for m in range(90)] +
                      [w[(bins == m) & ~fast].mean() if ((bins == m) & ~fast).any() else np.nan for m in range(90)])
    if rep < 50:
        pool_base["fast"].append(w[fast]); pool_base["std"].append(w[~fast])                                                       

def avg_base(k): return np.mean([r[k] for r in results_base])          # Average of metric k across all 500 runs
def sd_base(k):  return np.std([r[k] for r in results_base])           # Standard deviation of metric k across 500 runs


print(f"\nService time = {service_sec}s | {N_reps} replications | averages\n")
hdr = f"{'Scenario':22}{'wait fast':>10}{'wait standard':>10}{'wait ALL':>10}{'p90 fast':>10}{'p90 std':>10}{'served':>8}{'revenue':>10}{'end (min)':>10}"
print(hdr); print("-"*len(hdr))
print(f"{'Baseline':22}{avg_base('wait_fast'):10.1f}{avg_base('wait_std'):10.1f}{avg_base('wait_all'):10.1f}"
      f"{avg_base('p90_fast'):10.1f}{avg_base('p90_std'):10.1f}{avg_base('served'):8.0f}{avg_base('revenue'):10.0f}{avg_base('last_finish'):10.1f}")
