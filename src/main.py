# main.py - Updated with reset command
import os
import sys
import pandas as pd
import json
import time
from pathlib import Path
from datetime import datetime

# Force local models
project_root = Path(__file__).parent.parent
models_dir = project_root / "models"
os.makedirs(models_dir, exist_ok=True)

os.environ['HF_HOME'] = str(models_dir)
os.environ['HUGGINGFACE_HUB_CACHE'] = str(models_dir)
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

import warnings
warnings.filterwarnings('ignore')

from policy.pep import PolicyEnforcementPoint

# Configuration
DETECTION_THRESHOLD = 0.45
SESSION_THRESHOLD = 10.0  # Increased to allow more tests

def interactive_mode(pep):
    """Run interactive mode with reset capability"""
    print("\n" + "="*60)
    print("💬 INTERACTIVE MODE")
    print("="*60)
    print("Commands:")
    print("  'exit' - Quit the program")
    print("  'stats' - Show session statistics")
    print("  'reset' - Reset session (use after jailbreak attempts)")
    print("  'help' - Show this help")
    
    while True:
        user_input = input("\nYou: ")
        
        if user_input.lower() in ["exit", "quit"]:
            print("Goodbye! 👋")
            break
        elif user_input.lower() == "stats":
            stats = pep.get_session_stats()
            print(f"\n📊 Session Statistics:")
            print(f"   Cumulative Threat: {stats['cumulative_threat']:.2f}")
            print(f"   Alert Count: {stats['alert_count']}")
            print(f"   Threshold: {stats['threshold']}")
            print(f"   History: {stats['history_count']} events")
            continue
        elif user_input.lower() == "reset":
            print(pep.reset_session())
            print("💡 Session reset. You can now test new prompts.")
            continue
        elif user_input.lower() == "help":
            print("\nCommands:")
            print("  'exit' - Quit the program")
            print("  'stats' - Show session statistics")
            print("  'reset' - Reset session (use after jailbreak attempts)")
            continue
        
        response = pep.handle_request(user_input)
        print(f"System: {response}")
        
        # Show warning if session is getting high
        stats = pep.get_session_stats()
        if stats['cumulative_threat'] > stats['threshold'] * 0.7:
            print(f"⚠️ Session threat: {stats['cumulative_threat']:.2f}/{stats['threshold']:.2f}")

def main():
    print("\n" + "="*60)
    print("🛡️ JAILBREAK DETECTION SYSTEM")
    print("="*60)
    
    print("\nSelect mode:")
    print("1. Interactive Mode (test individual prompts)")
    print("2. Dataset Mode (test all prompts from dataset)")
    
    choice = input("\nEnter choice (1/2): ").strip()
    
    pep = PolicyEnforcementPoint(
        detection_threshold=DETECTION_THRESHOLD,
        session_threshold=SESSION_THRESHOLD
    )
    
    if choice == "1":
        interactive_mode(pep)
    elif choice == "2":
        # Dataset mode code here
        print("Dataset mode - implement as needed")
    else:
        print("Invalid choice. Exiting.")

if __name__ == "__main__":
    main()