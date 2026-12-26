class SpeedEstimator:
    def __init__(self):
        self.last_x = None
        self.last_y = None
        self.last_time = None

    def update(self, x, y, timestamp=1.0):
        if self.last_x is None:
            self.last_x = x
            self.last_y = y
            self.last_time = timestamp
            return None
        
        dx = x - self.last_x
        dy = y - self.last_y
        dt = timestamp - self.last_time
        
        self.last_x = x
        self.last_y = y
        self.last_time = timestamp
        
        if dt <= 0:
            return 0.0
            
        return (dx**2 + dy**2)**0.5 / dt
