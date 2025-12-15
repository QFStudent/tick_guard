import pandas as pd
import numpy as np
from tick_guard.tickguard import TickGuard
import cProfile
import pstats
from tqdm import tqdm


def profile_tickguard():
    n = int(10e6)
    start_time = pd.Timestamp('2025-01-01 00:00:00')
    dt_index = pd.date_range(start=start_time, periods=n, freq='ns')
    price = 600 + np.cumsum(np.random.normal(0, 1, size=n))

    price[60000] = 1e6
    price[60100] = 0.1
    price[80000] = 1000
    price[90000] = 2000

    # manually create some bad tick
    hp = {'window': 50000,
      'z_enter': 4.0,
      'z_exit': 1.5,
      'cool_off_ticks': 500}

    states = []
    inst = TickGuard(hp)
    for i in tqdm(range(n)): 
        inst.update(price[i], dt_index[i])
        states.append(inst.state)

        
cProfile.run('profile_tickguard()', 'output.prof')

# load and analyze the profile
p = pstats.Stats('output.prof')
p.strip_dirs()     # optional: remove long paths 
p.sort_stats('cumtime').print_stats(20)



