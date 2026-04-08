import requests

BASE_URL = "http://localhost:7860"

def run_task(task):
    print(f"\n--- Testing {task.upper()} ---")

    # reset
    r = requests.post(f"{BASE_URL}/reset", json={"task": task})
    data = r.json()

    # dummy smart answer (you can improve later)
    action = {
        "action": {
            "error_type": "node failure notready",
            "root_cause": "node became not ready causing pods eviction and service down",
            "suggested_fix": "restore node or replace and reschedule pods"
        }
    }

    r = requests.post(f"{BASE_URL}/step", json=action)
    result = r.json()

    print("Reward:", result["reward"])
    return result["reward"]


if __name__ == "__main__":
    scores = []
    for task in ["easy", "medium", "hard"]:
        scores.append(run_task(task))

    avg = sum(scores) / len(scores)
    print("\nAverage Score:", round(avg, 3))