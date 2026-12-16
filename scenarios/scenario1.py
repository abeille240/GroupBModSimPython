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

def make_students(rng): #here we pick between 0,1 and 2 corresponding to each time window of 30 minutes
    seg= rng.choice(3, size= N_students, p=[13*30/1500, 24*30/1500, 13*30/1500 ]) #the probability of students into differents time blocks (12:oo - 12:30 = 26%, 12:30- 13:00 = 48%, 13:00 - 13:30 = 26%)
    starts= np.array([0,30,60])[seg] #it converts the blocks into actual minutes
    arr= np.sort (starts + rng.uniform(0,30, N_students)) #arrival times of students sorted from the earliest to latest
    fast= np.zeros(N_students, bool) #starts with everyone having the standard plan (False values)
    fast[rng.choice(N_students, int(N_students*fast_pass), replace= False)]= True #it assigns randomly the fast pass to the students
    svc= rng.gamma(service_shape, service_time/service_shape, N_students)
    return arr, fast, svc #sends back arrivals, fast pass and service time


#core function 

def make_students(rng): #here we pick between 0,1 and 2 corresponding to each time window of 30 minutes
    seg= rng.choice(3, size= N_students, p=[13*30/1500, 24*30/1500, 13*30/1500 ]) #the probability of students into differents time blocks (12:oo - 12:30 = 26%, 12:30- 13:00 = 48%, 13:00 - 13:30 = 26%)
    starts= np.array([0,30,60])[seg] #it converts the blocks into actual minutes
    arr= np.sort (starts + rng.uniform(0,30, N_students)) #arrival times of students sorted from the earliest to latest
    fast= np.zeros(N_students, bool) #starts with everyone having the standard plan (False values)
    fast[rng.choice(N_students, int(N_students*fast_pass), replace= False)]= True #it assigns randomly the fast pass to the students
    svc= rng.gamma(service_shape, service_time/service_shape, N_students)
    return arr, fast, svc #sends back arrivals, fast pass and service time


def simulate( arr, fast, svc, counters, pooled, flexible): #there are 3 counters but 1 queue (we assume everyone here has the standard pass to compare later on)
    n=len(arr) #1500 students between 12:00 - 13h30
    
    key= np.zeros(n, int) if pooled else np.where(fast, 0,1) #pool=True means that everyone goes into the same queuing line, but when pooled=False there is the queue line for standard students (1) and fast pass (0)
    allowed_line= {'A': [0], "F": [0,1] if flexible else [0], "S": [1] } # allows the students to go to their respective lines --> and I added the flexible for scenario 3 
    queues= [deque(), deque()] #two waiting lines for fast pass and standard
    busy = [0]*len(counters) #tracks when each counter is free so a student can go in 
    wait = np.full(n, np.nan); finish = np.full(n, np.nan)     #this records every student wait time and finish time        
    t, nxt, done= 0,0,0 #t: is the current time on the clock, next: next student to arrive, done: students served so far
    
    while done < n:                                                    # Keep going until all n students are served
        while nxt < n and arr[nxt] <= t:                               # Add all students who have arrived by time t
            queues[key[nxt]].append(nxt); nxt += 1 #put the next student into their assigned queue and move to the next student
        for c, typ in enumerate(counters):                             # Check each counter c and its type type (baseline, fast pass, standard)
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


#FOR THE BASELINE, SCENARIO 1,2 AND 3 --> the results are in the google doc

def baseline(arr, fast, svc):   # no pass, 3 counters, one shared queue
    return simulate(arr, fast, svc, counters="AAA", pooled=True,  flexible=False)

rng = np.random.default_rng(seed)#fixed initial number to compare accross the 3 scenarios, makes a random number of students
results = {s: [] for s in names}
curve = {s: [] for s in names}          # mean wait by arrival minute
pool = {s: {"fast": [], "std": []} for s in names} #stores tbe individual wait times for the first rounds to check if the students are well distributed accross all of the service
for rep in range(N_reps): #repeat the lunch rush 500 times
    arr, fast, svc = make_students(rng)
    for name, run in zip(names, runners): #run the exact scenario for all of the students 
        w, f = run(arr, fast, svc)
        results[name].append(metrics(w, f, fast, name == names[0])) #you get the waiting time and the finish time
        bins = np.minimum(arr.astype(int), service_time-1)
        curve_base.append([w[(bins == m) & fast].mean() if ((bins == m) & fast).any() else np.nan for m in range(90)] +
                              [w[(bins == m) & ~fast].mean() if ((bins == m) & ~fast).any() else np.nan for m in range(90)]) #to append average wait per arrival minute of all the students
        if rep < 50: #we keep the data for the first 50 runs 
            pool[name]["fast"].append(w[fast]); pool[name]["std"].append(w[~fast]) #saves fast pass and standard pass waiting times

def avg(name, k): return np.mean([r[k] for r in results[name]]) #collects the metric k from every simulation (like the wait fast pass, wait all, revenue) returns the average of each variable for all of 500 days
def sd(name, k):  return np.std([r[k] for r in results[name]]) #and this helps us see the deviation of variation of differents days so it's more precise, because there are days that people wait longer...

# ---------------- table ----------------
print(f"\nService time = {service_sec}s | {N_reps} simulations\n")
hdr = f"{'Scenario':22}{'wait fast':>10}{' wait standard':>10}{' wait ALL':>10}{' p90 fast':>10}{' p90 std':>10}{' served':>8}{'revenue':>10}{' end (min)':>10}"
print(hdr); print("-"*len(hdr))
for s in names:
    print(f"{s:22}{avg(s,'wait_fast'):10.1f}{avg(s,'wait_std'):10.1f}{avg(s,'wait_all'):10.1f}"
          f"{avg(s,'p90_fast'):10.1f}{avg(s,'p90_std'):10.1f}{avg(s,'served'):8.0f}{avg(s,'revenue'):10.0f}{avg(s,'last_finish'):10.1f}")


