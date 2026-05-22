import os
from dotenv import load_dotenv
from huggingface_hub import InferenceClient

load_dotenv()
hf_token = os.getenv("HF_TOKEN")
client = InferenceClient(api_key=hf_token)

models = [
    "google/gemma-2-2b-it",
    "microsoft/Phi-3-mini-4k-instruct",
    "HuggingFaceH4/zephyr-7b-beta",
    "meta-llama/Llama-3.2-1B-Instruct"
]

for m in models:
    try:
        print(f"\nTrying {m}...")
        r = client.chat_completion(
            model=m,
            messages=[{"role": "user", "content": "Hi"}],
            max_tokens=10
        )
        print(f"SUCCESS ({m}):", r.choices[0].message.content)
        break
    except Exception as e:
        print(f"ERROR ({m}):", str(e)[:200])
