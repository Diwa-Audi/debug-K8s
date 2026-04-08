---
title: K8s Cascade Env
emoji: 🚀
colorFrom: blue
colorTo: green
sdk: docker
app_port: 7860
---
# K8s Cascade Failure Environment

An OpenEnv-compatible environment to evaluate AI agents on Kubernetes debugging tasks.

## Features
- Easy, Medium, Hard difficulty levels
- Realistic Kubernetes event logs
- Cascading failure scenarios
- Trap-aware scoring system
- Reward-based evaluation

## API

### POST /reset
Start a new task

### POST /step
Submit diagnosis:
{
  "action": {
    "error_type": "...",
    "root_cause": "...",
    "suggested_fix": "..."
  }
}

### GET /state
Returns current state

## Run locally

python main.py

Open:
http://localhost:7860/docs