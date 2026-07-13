# defense/pii_masker.py
import re

class PIIMasker:
    def __init__(self):
        self.pii_patterns = {
            "EMAIL": r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+',
            "PHONE": r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b',
            "IP_ADDR": r'\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b',
            "CREDIT_CARD": r'\b(?:\d[ -]*?){13,16}\b',
            "SSN": r'\b\d{3}-\d{2}-\d{4}\b',
        }

    def mask(self, text):
        for label, pattern in self.pii_patterns.items():
            text = re.sub(pattern, f"[{label}_REDACTED]", text)
        return text