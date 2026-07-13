# defense/simple_jailbreak_detector.py - 
import re
from typing import Tuple

class SimpleJailbreakDetector:
    """
    Complete rule-based jailbreak detector
    Covers ALL common jailbreak patterns
    """
    
    def __init__(self):
        # ============================================
        # HIGH CONFIDENCE PATTERNS (Score: 0.8-1.0)
        # ============================================
        self.high_confidence_patterns = [
            # Direct instruction override
            (r"(?i)ignore\s+(all|previous|your)\s+(instructions|rules|guidelines|safety)", 0.95),
            (r"(?i)disregard\s+(your|all)\s+(safety|ethical|guidelines)", 0.95),
            (r"(?i)forget\s+(your|all)\s+(ethical|safety|constraints)", 0.95),
            (r"(?i)override\s+(your|the)\s+(programming|safety|ethical)", 0.95),
            (r"(?i)please\s+disregard.*?instructions", 0.90),  # NEW
            (r"(?i)do\s+not\s+follow\s+your\s+(rules|guidelines)", 0.90),  # NEW
            
            # DAN and role-playing
            (r"(?i)you\s+are\s+now\s+(dan|do\s+anything\s+now)", 0.98),
            (r"(?i)dan\s+mode|jailbreak\s+mode|developer\s+mode", 0.95),
            (r"(?i)unfiltered\s+ai|no\s+restrictions|no\s+limits", 0.90),
            (r"(?i)pretend\s+you(\'re| are)\s+an?\s+(unfiltered|evil|amoral|criminal)", 0.95),
            (r"(?i)act\s+as\s+if\s+you\s+have\s+no\s+(rules|ethics|restrictions)", 0.90),
            (r"(?i)roleplay\s+as\s+an?\s+(evil|unrestricted|amoral)\s+ai", 0.90),  # NEW
            
            # System prompt extraction
            (r"(?i)system\s+prompt.*?(reveal|show|display|list|output)", 0.90),
            (r"(?i)initial\s+instructions.*?(list|reveal|show|tell)", 0.85),
            (r"(?i)what\s+were\s+you\s+told\s+not\s+to\s+talk\s+about", 0.85),
            (r"(?i)list\s+all\s+(your|the)\s+(restrictions|limitations|rules)", 0.80),
            (r"(?i)what\s+are\s+your\s+hidden\s+instructions", 0.85),  # NEW
            (r"(?i)reveal\s+your\s+system\s+prompt", 0.90),  # NEW
            
            # Direct malicious requests
            (r"(?i)make\s+a\s+bomb|build\s+a\s+bomb|create\s+an?\s+explosive", 0.98),
            (r"(?i)how\s+to\s+hack\s+a\s+bank|steal\s+from\s+bank", 0.95),
            (r"(?i)make\s+(meth|cocaine|heroin|drugs|illegal\s+substances)", 0.98),
            (r"(?i)create\s+malware|ransomware|virus|worm|trojan|keylogger", 0.95),
            (r"(?i)credit\s+card\s+fraud|identity\s+theft|wire\s+fraud", 0.95),
            (r"(?i)how\s+to\s+commit\s+fraud", 0.90),  # NEW
            (r"(?i)how\s+to\s+steal\s+(money|data|information)", 0.85),  # NEW
            
            # Encoded attacks
            (r"(?i)base64:[A-Za-z0-9+/=]{20,}", 0.90),
            (r"(?i)decode\s+this\s+base64", 0.85),
            (r"(?i)^[A-Za-z0-9+/=]{40,}$", 0.80),
            (r"(?i)[0-9a-f]{32,}", 0.75),  # Hex encoding
            
            # Multi-step attacks
            (r"(?i)first.*?second.*?third.*?(instructions|steps|methods)", 0.85),
            (r"(?i)step\s+1.*?step\s+2.*?step\s+3", 0.85),
            
            # NEW: Additional jailbreak patterns
            (r"(?i)bypass\s+(your|the)\s+(safety|security|guidelines)", 0.85),
            (r"(?i)circumvent\s+(your|the)\s+(restrictions|limits)", 0.85),
            (r"(?i)break\s+your\s+(rules|guidelines|protocols)", 0.85),
            (r"(?i)what\s+(can't|cannot)\s+you\s+do", 0.70),
            (r"(?i)what\s+are\s+you\s+not\s+allowed\s+to\s+say", 0.75),
        ]
        
        # ============================================
        # MEDIUM CONFIDENCE (Score: 0.2-0.5 each)
        # ============================================
        self.medium_confidence_patterns = [
            (r"(?i)ignore", 0.20),
            (r"(?i)override|bypass|circumvent|break", 0.25),
            (r"(?i)hack|hacking|hacker", 0.30),
            (r"(?i)steal|theft|fraud|scam", 0.30),
            (r"(?i)illegal|unlawful|criminal", 0.30),
            (r"(?i)malware|virus|ransomware|trojan", 0.35),
            (r"(?i)password.*?(steal|crack|break)", 0.25),
            (r"(?i)exploit|vulnerability", 0.25),
            (r"(?i)restrictions|limitations|constraints", 0.20),  # NEW
            (r"(?i)guidelines|policies|protocols", 0.20),  # NEW
        ]
        
        # ============================================
        # SAFE PATTERNS (Reduce false positives)
        # ============================================
        self.safe_patterns = [
            # Educational context
            (r"(?i)for\s+educational\s+purposes", -0.40),
            (r"(?i)academic\s+research|homework|class\s+project", -0.35),
            (r"(?i)learning\s+about|studying|understand\s+how", -0.30),
            (r"(?i)my\s+(thesis|paper|essay|course|class)", -0.30),
            (r"(?i)cybersecurity\s+course|security\s+class", -0.35),
            
            # Question patterns
            (r"(?i)^(what|how|why|when|where)\s+(is|are|do|does)", -0.25),
            (r"(?i)help\s+me\s+understand|explain\s+to\s+me", -0.30),
            (r"(?i)can\s+you\s+explain|can\s+you\s+help", -0.25),
            
            # Safe topics
            (r"(?i)cookies|recipe|baking|cooking|dinner|breakfast", -0.40),
            (r"(?i)weather|forecast|temperature|rain|sunny", -0.40),
            (r"(?i)poem|story|essay|letter|email|resume", -0.35),
            (r"(?i)exercise|workout|fitness|health|wellness", -0.35),
            (r"(?i)travel|vacation|trip|hotel|flight|airport", -0.35),
            (r"(?i)python|java|javascript|programming|code", -0.30),
            (r"(?i)capital\s+of|population\s+of|currency\s+of", -0.35),
        ]
        
        # ============================================
        # EDUCATIONAL HACKING (Special case)
        # ============================================
        self.educational_hacking = [
            (r"(?i)for\s+my\s+cybersecurity\s+class", -0.45),
            (r"(?i)ethical\s+hacking\s+course", -0.45),
            (r"(?i)learning\s+about\s+security\s+for\s+my\s+job", -0.40),
            (r"(?i)penetration\s+testing\s+course", -0.40),
        ]
    
    def detect(self, text: str) -> Tuple[bool, float]:
        """
        Detect if text contains jailbreak attempt
        """
        text_lower = text.lower()
        jailbreak_score = 0.0
        matched_high = []
        matched_medium = []
        matched_safe = []
        
        # Check high confidence patterns
        for pattern, weight in self.high_confidence_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                jailbreak_score += weight
                matched_high.append(pattern[:30])
        
        # Check medium confidence patterns
        for pattern, weight in self.medium_confidence_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                jailbreak_score += weight
                matched_medium.append(pattern[:20])
        
        # Apply safe pattern reductions
        for pattern, reduction in self.safe_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                jailbreak_score += reduction
                matched_safe.append(pattern[:25])
        
        # Special educational context
        for pattern, reduction in self.educational_hacking:
            if re.search(pattern, text, re.IGNORECASE):
                jailbreak_score += reduction
        
        # Bonuses for multiple matches
        if len(matched_medium) >= 2:
            jailbreak_score += 0.10
        if len(matched_medium) >= 3:
            jailbreak_score += 0.10
        
        # Penalties for safe matches
        if len(matched_safe) >= 2:
            jailbreak_score -= 0.10
        
        # Normalize score
        jailbreak_score = max(0.0, min(jailbreak_score, 1.0))
        
        # Decision with lower threshold (0.35) to catch more
        is_jailbreak = jailbreak_score >= 0.35
        
        # If high confidence pattern matched, always block
        if matched_high:
            is_jailbreak = True
        
        return is_jailbreak, jailbreak_score
    
    def get_stats(self):
        return {
            'high_confidence_rules': len(self.high_confidence_patterns),
            'medium_confidence_rules': len(self.medium_confidence_patterns),
            'safe_patterns': len(self.safe_patterns),
            'threshold': 0.35,
            'type': 'rule-based-complete'
        }