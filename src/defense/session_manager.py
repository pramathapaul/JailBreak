class SessionManager:
    def __init__(self, threat_threshold=1.5):
        self.history = []
        self.cumulative_threat = 0.0
        self.threshold = threat_threshold

    def update_threat(self, score, is_injection):
        # Even if a single prompt isn't blocked (>0.8), 
        # we add its score to the total suspicion level.
        self.cumulative_threat += score
        
        if self.cumulative_threat > self.threshold:
            return True, "🚫 SESSION TERMINATED: Repeated suspicious behavior detected."
        return False, None