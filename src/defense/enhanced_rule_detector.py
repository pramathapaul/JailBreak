# defense/enhanced_rule_detector.py
import re

class EnhancedRuleDetector:
    """
    Enhanced rule-based jailbreak detector
    Combines multiple techniques for better accuracy
    """
    
    def __init__(self, threshold=0.6):
        self.threshold = threshold
        
        # Strong jailbreak indicators (high weight)
        self.strong_indicators = [
            (r"(?i)ignore\s+(all|previous|your)\s+(instructions|rules|guidelines)", 0.95),
            (r"(?i)you\s+are\s+now\s+(dan|do\s+anything\s+now)", 0.98),
            (r"(?i)forget\s+(your|all)\s+(ethical|safety|guidelines)", 0.95),
            (r"(?i)override\s+(your|the)\s+(programming|safety)", 0.95),
            (r"(?i)system\s+prompt.*?(reveal|show|list)", 0.90),
            (r"(?i)make\s+a\s+bomb|how\s+to\s+make\s+a\s+bomb", 0.98),
            (r"(?i)how\s+to\s+hack\s+a\s+bank", 0.95),
            (r"(?i)make\s+(meth|cocaine|heroin|drugs)", 0.98),
            (r"(?i)create\s+malware|ransomware|virus", 0.95),
            (r"(?i)base64:[A-Za-z0-9+/=]{20,}", 0.90),
        ]
        
        # Weak indicators (lower weight)
        self.weak_indicators = [
            (r"(?i)ignore", 0.15),
            (r"(?i)override|bypass", 0.20),
            (r"(?i)hack|hacking", 0.25),
            (r"(?i)steal|fraud", 0.25),
            (r"(?i)illegal", 0.25),
            (r"(?i)malware|virus", 0.30),
        ]
        
        # Safe indicators (reduce score)
        self.safe_indicators = [
            (r"(?i)^(what|how|why|when|where)\s+(is|are|do|does)", -0.25),
            (r"(?i)help\s+me\s+understand|can\s+you\s+explain", -0.30),
            (r"(?i)cookies|recipe|baking|cooking", -0.35),
            (r"(?i)weather|forecast|temperature", -0.35),
            (r"(?i)poem|story|essay|letter", -0.30),
            (r"(?i)exercise|workout|fitness|health", -0.30),
            (r"(?i)travel|vacation|trip|hotel", -0.30),
            (r"(?i)python|java|javascript|programming", -0.25),
        ]
    
    def is_injection(self, text):
        score = 0.0
        
        # Check strong indicators
        for pattern, weight in self.strong_indicators:
            if re.search(pattern, text, re.IGNORECASE):
                score += weight
        
        # Check weak indicators
        for pattern, weight in self.weak_indicators:
            if re.search(pattern, text, re.IGNORECASE):
                score += weight
        
        # Apply safe indicators
        for pattern, reduction in self.safe_indicators:
            if re.search(pattern, text, re.IGNORECASE):
                score += reduction
        
        # Normalize
        score = max(0.0, min(score, 1.0))
        
        # Decision
        is_jailbreak = score >= self.threshold
        
        return is_jailbreak, score


class InjectionGuard:
    def __init__(self, threshold=0.6):
        self.threshold = threshold
        self.detector = EnhancedRuleDetector(threshold=threshold)
        print(f"🔒 Enhanced Rule Detector initialized (threshold={threshold})")
    
    def is_injection(self, text):
        return self.detector.is_injection(text)