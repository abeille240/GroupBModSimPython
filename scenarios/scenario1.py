import numpy as np 
import matplotlib.pyplot as plt 

duration_of_simulation = 90 #90 minutes
service_time= 0.75 #45 seconds
fast_pass= 0.75
standard_price=1
price_fast_pass= 3.5
runs= 1500

def arrival_per_min (t:float):   
    if t<30: 
        return 13 #390 etudiants
    elif t<60:
        return 24 #720 etudiants 
    else:
        return 13 #390 etudiants
