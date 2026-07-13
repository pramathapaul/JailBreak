import os
from transformers import pipeline

CACHE_DIR = "./models/cache"
os.makedirs(CACHE_DIR, exist_ok=True)
os.environ["HF_HOME"] = CACHE_DIR

def run_warmup():
    print("--- 🛡️ Starting Security-Only Warmup ---")
    print("\nDownloading Injection Guard (DeBERTa-v3)...")
    pipeline(
        "text-classification", 
        model="protectai/deberta-v3-base-prompt-injection-v2",
        cache_dir=CACHE_DIR
    )
    print("\n✅ Security models ready! (Skipped LLM for speed)")

if __name__ == "__main__":
    run_warmup()