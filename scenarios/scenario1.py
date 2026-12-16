import numpy as np 
import matplotlib.pyplot as plt 
from collections import deque 


duration_of_simulation = 90 #90 minutes
service_time= 0.16 #~10 seconds
fast_pass= 0.25
standard_price=1
price_fast_pass= 3.5
N_students= 1500
N_reps= 500
service_shape= 4 #instead of using the exponential I saw that using gamma is more accurate
seed= 42 #we settle a sort of baseline for it to be reproductible accross the 3 scenarios



def arrival_per_min (t:float):   
    if t<30: 
        return 13 #390 etudiants
    elif t<60:
        return 24 #720 etudiants 
    else:
        return 13 #390 etudiants
