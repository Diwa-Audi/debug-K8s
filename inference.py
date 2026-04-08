import os
import requests

API_BASE_URL = os.getenv("API_BASE_URL", "https://diwaaudi-k8s-cascade-env.hf.space")
MODEL_NAME = os.getenv("MODEL_NAME", "dummy-model")
HF_TOKEN = os.getenv("HF_TOKEN")


def run():
    print("START")

    # Reset environment
    r = requests.post(f"{API_BASE_URL}/reset", json={"task": "easy"})
    obs = r.json()["observation"]
    print("STEP: reset done")

    # Dummy action
    action = {
        "action": {
            "error_type": "node failure",
            "root_cause": "node not ready",
            "suggested_fix": "restart node"
        }
    }

    r = requests.post(f"{API_BASE_URL}/step", json=action)
    result = r.json()

    print("STEP: action sent")
    print("RESULT:", result)

    print("END")


if __name__ == "__main__":
    run()