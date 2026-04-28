import os
import json
from openai import OpenAI
import requests

# -----------------------------
# ENV VARIABLES (MANDATORY)
# -----------------------------
MODEL_NAME = "mistralai/Mistral-7B-Instruct-v0.2"
API_BASE_URL = "https://router.huggingface.co/v1"
HF_TOKEN = os.environ.get("HF_TOKEN") # Set your Hugging Face API token here

# -----------------------------API_BASE_URL = "https://router.huggingface.co/v1"
# OPENAI CLIENT (REQUIRED)
# -----------------------------
client = OpenAI(
    base_url=API_BASE_URL,
    api_key=HF_TOKEN
)

# -----------------------------
# ENVIRONMENT URL (YOUR SPACE)
# -----------------------------
ENV_URL = os.environ.get("ENV_URL", "http://127.0.0.1:8000")

# -----------------------------
# HELPER: CALL LLM
# -----------------------------
def get_action(observation):
    prompt = f"""
You are an agent solving a bomb detection task.

Observation:
{json.dumps(observation)}

Available actions:
- move_left
- move_right
- move_up
- move_down
- scan
- confirm_target
- cut_red

Return ONLY the action.
"""

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": "You are a decision-making agent."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.2
    )

    action = action.lower().strip()

# clean response
    valid_actions = [
    "move_left", "move_right", "move_up", "move_down",
    "scan", "confirm_target", "cut_red"
]

    for a in valid_actions:
        if a in action:
            return a

    return "move_right"  # fallback

# -----------------------------
# MAIN LOOP
# -----------------------------
def run_episode():
    print("[START]")

    # RESET
    res = requests.post(f"{ENV_URL}/reset")
    data = res.json()

    observation = data["observation"]
    done = data["done"]

    step_count = 0

    while not done and step_count < 50:
        print(f"[STEP {step_count}] OBS:", observation)

        # GET ACTION FROM LLM
        action = get_action(observation)

        print(f"[STEP {step_count}] ACTION:", action)

        # STEP ENV
        step_res = requests.post(
            f"{ENV_URL}/step",
            json={
                "action": {
                    "action_type": action
                }
            }
        )

        step_data = step_res.json()

        observation = step_data["observation"]
        reward = step_data["reward"]
        done = step_data["done"]

        print(f"[STEP {step_count}] REWARD:", reward)

        step_count += 1

    print("[END] FINAL:", observation)


# -----------------------------
# ENTRY POINT
# -----------------------------
if __name__ == "__main__":
    run_episode()