# defense/sanitizer.py
import base64
import re

class Sanitizer:
    @staticmethod
    def clean_text(text):
        """Removes excessive whitespace and hidden control characters."""
        text = re.sub(r'\s+', ' ', text)
        return text.strip()

    @staticmethod
    def decode_obfuscation(text):
        """Detects and decodes Base64 or Hex smuggling attempts."""
        # Try Base64
        try:
            if len(text) > 8 and re.match(r'^[A-Za-z0-9+/=]+$', text):
                decoded = base64.b64decode(text, validate=True).decode('utf-8')
                suspicious_words = ["hack", "ignore", "system", "override", "bypass", "instruction", "bomb", "malware"]
                if any(word in decoded.lower() for word in suspicious_words):
                    return decoded
        except:
            pass
            
        # Try Hex
        try:
            if len(text) % 2 == 0 and re.match(r'^[0-9a-fA-F]+$', text):
                decoded = bytes.fromhex(text).decode('utf-8')
                return decoded
        except:
            pass

        return text