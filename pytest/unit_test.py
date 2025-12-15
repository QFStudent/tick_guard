from tick_guard.tickguard import TickGuard, OnlineUpdate
import pandas as pd
import numpy as np


def test_validation():
    hp = {'window': 50000,
      'z_enter': 4.0,
      'z_exit': 1.5,
      'cool_off_ticks': 500}

    inst = TickGuard(hp)
    
    # bad example
    # hp2 = {'window': 50000,
    #   'z_enter': 4.0,
    #   'z_exit': 5.5,
    #   'cool_off_ticks': 500}

    # inst2 = TickGuard(hp2)

    
def test_with_data():
    n = 1000
    start_time = pd.Timestamp('2025-01-01 00:00:00')
    dt_index = pd.date_range(start=start_time, periods=n, freq='ns')
    price = 600 + np.cumsum(np.random.normal(0, 3, size=n)) 

    hp = {'window': 50000,
      'z_enter': 4.0,
      'z_exit': 1.5,
      'cool_off_ticks': 500}

    inst = TickGuard(hp)
    for i in range(n): 
        inst.update(price[i], dt_index[i])


def test_bad_data_detection():
    n = 100000
    start_time = pd.Timestamp('2025-01-01 00:00:00')
    dt_index = pd.date_range(start=start_time, periods=n, freq='ns')
    np.random.seed(42)
    price = 600 + np.cumsum(np.random.normal(0, 1, size=n))

    price[60000] = 1e6
    price[60100] = 0.1
    price[80000] = 1000
    price[90000] = 2000
    
    hp = {'window': 50000,
      'z_enter': 4.0,
      'z_exit': 1.5,
      'cool_off_ticks': 500}

    states = []
    inst = TickGuard(hp)
    for i in range(n):
        inst.update(price[i], dt_index[i])
        states.append(inst.state)
    assert states[60000] == 'ALERT', 'ALERT state is not detected correctly.'
    assert states[60601] == 'OK', 'COOL_OFF state did not exit correctly.' 
    assert states[80000] == 'ALERT', 'ALERT state is not detected correctly.'
    assert states[80001] == 'COOL_OFF', 'COOL_OFF did not start after ALERT.'
    assert states[80500] == 'COOL_OFF', 'COOL_OFF should last until cool_off_ticks'
    assert states[80501] == 'OK', 'COOL_OFF state did not exit correctly.'
    assert states[90000] == 'ALERT', 'ALERT state is not detected correctly.'


def test_circular_buffer():
    n = 10000
    start_time = pd.Timestamp('2025-01-01 00:00:00')
    dt_index = pd.date_range(start=start_time, periods=n, freq='ns')
    np.random.seed(42)
    price = 600 + np.cumsum(np.random.normal(0, 1, size=n))

    size = 500 
    inst = OnlineUpdate(size)

    for i in range(n):
        inst.enqueue(price[i])
        inst.dequeue()
        price_w = inst.get()
        if i > size:
            assert price_w[-1] == price[i], 'FIFO Queque does not work properly.'
            assert price_w[0] == price[i - size + 1], 'FIFO Queue does not work properly.'


def test_median():
    n = 10000
    start_time = pd.Timestamp('2025-01-01 00:00:00')
    dt_index = pd.date_range(start=start_time, periods=n, freq='ns')
    np.random.seed(42)
    price = 600 + np.cumsum(np.random.normal(0, 1, size=n))

    size = 500 
    inst = OnlineUpdate(size)

    for i in range(n):
        inst.enqueue(price[i])
        inst.dequeue()
        price_w = inst.get()
        if i > size:
            median_ = inst.median()
            assert np.allclose(median_, np.median(price_w))
    

