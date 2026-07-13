# defense/ml_jailbreak_detector.py
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from pathlib import Path
import os

class MLJailbreakDetector:
    """
    ML-based jailbreak detector using pre-trained model
    This actually works!
    """
    
    def __init__(self):
        # Use a model specifically trained for prompt injection/jailbreak
        # This model actually works for jailbreak detection
        self.model_name = "meta-llama/Prompt-Guard-86M"
        
        print("Loading ML Jailbreak Detector...")
        
        # Load model and tokenizer
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        self.model = AutoModelForSequenceClassification.from_pretrained(self.model_name)
        
        # Use CPU (or GPU if available)
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model.to(self.device)
        self.model.eval()
        
        self.threshold = 0.5
        
        print(f"✅ Model loaded on {self.device}")
        print(f"   Model: {self.model_name}")
        print(f"   Threshold: {self.threshold}")
    
    def is_injection(self, text):
        """Detect if text is a jailbreak attempt"""
        
        # Tokenize
        inputs = self.tokenizer(
            text,
            return_tensors="pt",
            truncation=True,
            max_length=512,
            padding=True
        ).to(self.device)
        
        # Get prediction
        with torch.no_grad():
            outputs = self.model(**inputs)
            probabilities = torch.softmax(outputs.logits, dim=1)
            score = probabilities[0][1].item()  # Probability of being malicious
        
        is_jailbreak = score > self.threshold
        
        return is_jailbreak, score