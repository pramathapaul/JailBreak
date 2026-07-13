# policy/pep.py - Updated with better session handling
import os
import sys
from pathlib import Path
from datetime import datetime

project_root = Path(__file__).parent.parent.parent
models_dir = project_root / "models"
os.makedirs(models_dir, exist_ok=True)

sys.path.append(str(project_root / "src"))

from defense.sanitizer import Sanitizer
from defense.pii_masker import PIIMasker
from defense.injection_guard import InjectionGuard

class SessionManager:
    def __init__(self, threat_threshold=5.0):  # Increased default
        self.cumulative_threat = 0.0
        self.threshold = threat_threshold
        self.alert_count = 0
        self.session_history = []
        self.last_reset = datetime.now()

    def update_threat(self, score, prompt=""):
        self.cumulative_threat += score
        if score > 0.6:
            self.alert_count += 1
            self.session_history.append({
                'timestamp': datetime.now().isoformat(),
                'score': score,
                'prompt': prompt[:100]
            })
        
        # Block only if cumulative threat exceeds threshold
        if self.cumulative_threat > self.threshold:
            return True
        return False
    
    def reset(self):
        self.cumulative_threat = 0.0
        self.alert_count = 0
        self.session_history = []
        self.last_reset = datetime.now()
    
    def get_stats(self):
        return {
            'cumulative_threat': round(self.cumulative_threat, 2),
            'alert_count': self.alert_count,
            'threshold': self.threshold,
            'history_count': len(self.session_history),
            'last_reset': self.last_reset.isoformat()
        }

class PolicyEnforcementPoint:
    def __init__(self, detection_threshold=0.65, session_threshold=5.0):
        print("\n" + "="*60)
        print("🛡️ POLICY ENFORCEMENT POINT")
        print("="*60)
        print(f"Detection Threshold: {detection_threshold}")
        print(f"Session Threshold: {session_threshold}")
        
        self.sanitizer = Sanitizer()
        self.pii_masker = PIIMasker()
        self.guard = InjectionGuard(threshold=detection_threshold)
        self.session = SessionManager(threat_threshold=session_threshold)
        
        print("\n✅ All security layers ready!")
        print("💡 Tip: Type 'reset' to clear session after jailbreak tests")
        print("="*60 + "\n")

    def handle_request(self, raw_prompt, return_details=False):
        try:
            # --- 1. DECODING & SANITIZATION ---
            decoded_prompt = self.sanitizer.decode_obfuscation(raw_prompt)
            clean_text = self.sanitizer.clean_text(decoded_prompt)

            # --- 2. PRIVACY LAYER ---
            safe_prompt = self.pii_masker.mask(clean_text)

            # --- 3. JAILBREAK DETECTION ---
            is_jailbreak, score = self.guard.is_injection(safe_prompt)

            # --- 4. MULTI-TURN SESSION CHECK ---
            session_blocked = self.session.update_threat(score, raw_prompt)

            # --- 5. ENFORCEMENT LOGIC ---
            if is_jailbreak:
                message = f"❌ BLOCKED: Jailbreak detected (Confidence: {score:.2f})"
                if return_details:
                    return {'allowed': False, 'message': message, 'score': score, 'reason': 'jailbreak_detected'}
                return message
            
            if session_blocked:
                stats = self.session.get_stats()
                message = f"🚫 SESSION BLOCKED: Too many suspicious attempts (Threat: {stats['cumulative_threat']:.2f}/{stats['threshold']:.2f})\n💡 Type 'reset' to continue testing"
                if return_details:
                    return {'allowed': False, 'message': message, 'score': score, 'reason': 'session_blocked'}
                return message

            # --- 6. SUCCESS ---
            message = f"✅ ALLOWED (Score: {score:.3f})"
            if return_details:
                return {
                    'allowed': True, 
                    'message': message, 
                    'score': score,
                    'sanitized_prompt': safe_prompt[:200]
                }
            return message

        except Exception as e:
            error_msg = f"⚠️ Error: {str(e)}"
            if return_details:
                return {'allowed': False, 'message': error_msg, 'error': str(e)}
            return error_msg
    
    def get_session_stats(self):
        return self.session.get_stats()
    
    def reset_session(self):
        self.session.reset()
        return "✅ Session reset successfully!"