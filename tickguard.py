# tickguard.py
import numpy as np
from sortedcontainers import SortedList


class OnlineUpdate:
    """
    Online update based on circular queue
    and SortedList 
    """
    def __init__(self, size: int):
        self.buffer = np.zeros(size)   # zeros is safer than empty
        self.sorted_vals = SortedList() 
        self.size = size
        self.count = 0 
        self.head = 0
        self.tail = -1

    def enqueue(self, value: float):
        if self.isFull():
            head_value = self.buffer[self.head]
            self.sorted_vals.remove(head_value)
        
        self.tail = (self.tail + 1) % self.size
        self.buffer[self.tail] = value
        self.sorted_vals.add(value)     # O(logn)
        if self.count < self.size: 
            self.count += 1 

    def dequeue(self):
        if self.isEmpty():
            return False
        
        self.head = (self.head + 1) % self.size

    def isEmpty(self):
        return self.count == 0

    def isFull(self):
        return self.count == self.size

    def get(self):
        return np.concatenate([self.buffer[self.head:], self.buffer[:self.tail+1]])
        
    def median(self):
        n = len(self.sorted_vals)
        if n == 0:
            return None
        elif n % 2 == 1:
            return self.sorted_vals[n // 2]
        else:
            return (self.sorted_vals[n // 2 - 1] + self.sorted_vals[n // 2]) / 2

    
class TickGuard:
    def __init__(self, hp: dict):
        """
        hp must contain the hyper-parameters described in the brief.
        All validation happens here; raise ValueError on bad input.
        """
        self._z_enter = None
        self._z_exit = None
        self._state = "OK"
        for k, v in hp.items():
            setattr(self, k, v)

        self.circular_queue = OnlineUpdate(self.window)
        # self.circular_queue = CircularQueue(self.window)
        self.cool_off_counter = 0
        self.count = 0 
        
    @property
    def window(self):
        return self._window

    @window.setter
    def window(self, value: int):
        if value <= 0:
            raise ValueError("Window size must be larger than 0.")
        self._window = value

    @property
    def z_enter(self):
        return self._z_enter

    @z_enter.setter
    def z_enter(self, value: float):
        if self._z_exit is not None and value < self._z_exit:
            raise ValueError("z_enter must be larger than z_exit.")
        if value <= 0:
            raise ValueError("z_enter must be larger than 0.")
        self._z_enter = value

    @property
    def z_exit(self):
        return self._z_exit

    @z_exit.setter
    def z_exit(self, value: float):
        if self._z_enter is not None and value > self._z_enter:
            raise ValueError("z_exit must be smaller than z_enter.")
        if value <= 0:
            raise ValueError("z_exit must be larger than 0.")

        self._z_exit = value

    @property
    def cool_off_ticks(self):
        return self._cool_off_ticks

    @cool_off_ticks.setter
    def cool_off_ticks(self, value: float):
        if value < 0:
            raise ValueError("cool_off_ticks must be larger than 0.")
        self._cool_off_ticks = value

    @property
    def state(self):
        return self._state

    @state.setter
    def state(self, value: str):
        if value not in ['OK', 'ALERT', 'COOL_OFF']:
            raise ValueError("Can not assign other state name.")
        self._state = value 
        
    def update(self, px: float, ts_ns: int) -> str:
        """
        Parameters
        ----------
        px     : last-traded price (float)
        ts_ns  : exchange timestamp, int nanoseconds, non-decreasing

        Returns
        -------
        str : one of {"OK", "ALERT", "COOL_OFF"}

        Constraints
        -----------
        Must be 100 % deterministic given identical call sequence.
        """
        self.circular_queue.enqueue(px)
        self.circular_queue.dequeue()
        
        self.count += 1
        if self.count <= self.window:  # warmup stage 
            return self.state

        prices_w = self.circular_queue.get()
        median_w = self.circular_queue.median() 
        abs_dev_w = np.abs(prices_w - median_w)   # since median_w is changing for each tick, we cannot write a sequential version for this calculation 
        MAD_w = np.median(abs_dev_w)
        ROBUST_Z_t = 0.6745 * (px - median_w) / max(MAD_w, 1e-12)

        if self.state == "OK": 
            if np.abs(ROBUST_Z_t) >= self.z_enter:
                self.state = "ALERT"
            else:
                self.state = "OK"                
        elif self.state == "ALERT":
            self.state = "COOL_OFF"
            self.cool_off_counter += 1 
        elif self.state == "COOL_OFF":
            if np.abs(ROBUST_Z_t) >= self.z_enter:
                self.cool_off_counter = 0
            elif (self.cool_off_counter >= self.cool_off_ticks) and (np.abs(ROBUST_Z_t) <= self.z_exit):
                self.state = "OK"
                self.cool_off_counter = 0
            else:
                self.cool_off_counter += 1  
        else:
            raise ValueError('State does not exist.')




