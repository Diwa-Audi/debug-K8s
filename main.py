from fastapi import FastAPI, HTTPException #api banane ke liye and error handling
from fastapi.middleware.cors import CORSMiddleware 
from pydantic import BaseModel #structured data
from typing import Optional
from pydantic import BaseModel
from typing import Dict, Any

from tasks.easy import EasyTask
from tasks.medium import MediumTask
from tasks.hard import HardTask


# Pydantic Models
class Observation(BaseModel):
    log: str
    instructions: str
    difficulty: str


class StepResponse(BaseModel):
    observation: Dict[str, Any]
    reward: float
    done: bool
    info: Dict[str, Any]


class ResetResponse(BaseModel):
    observation: Dict[str, Any]


class StateResponse(BaseModel):
    observation: Dict[str, Any]
    done: bool
    steps: int
    task: str


class ResetRequest(BaseModel):
    task: str = "easy"


class Action(BaseModel):
    error_type: str
    root_cause: str
    suggested_fix: str


class StepRequest(BaseModel):
    action: Action


# Task Setup

TASKS = {
    "easy": EasyTask(), #object of class EasyTask
    "medium" : MediumTask(),
    "hard": HardTask(),
}


# Ye line backend server initialize karti hai
app = FastAPI(title="K8sEnv - Kubernetes Event Log  Analyser", version="1.0.0")

# Middleware (CORS) : CORS = Cross-Origin Resource Sharing
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    # Headers = extra information jo request ya response ke saath bheji jaati hai (key-value format me)
    allow_headers=["*"],
)


"""
task — the actual task object (EasyTask, MediumTask, HardTask)
episode — the current scenario (which log, what the expected answer is)
done — whether the episode is finished
steps — how many steps taken
task_name — the string name ("easy", "medium", "hard")
"""

#env_state = ek variable (dictionary) jo environment ki current condition store karta hai
env_state = {
    "task": None,
    "episode": None,
    "done": False,
    "steps": 0,
    "task_name": None,
}


# RESET
@app.post("/reset", response_model=ResetResponse)  # Decorator (Post Request : client to server data sending)
def reset(req: ResetRequest):
    if req.task not in ["easy", "medium", "hard"]:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown Task'{req.task}'. Choose from : easy , medium , hard",
        )

    task = TASKS[req.task]
    episode = task.reset()

    env_state["task"] = task
    env_state["episode"] = episode #current problem
    env_state["task_name"] = req.task
    env_state["done"] = False
    env_state["steps"] = 0

    return {
        "observation": episode["observation"]
    }


# STEP
@app.post("/step", response_model=StepResponse)
def step(req: StepRequest):
    if env_state["task"] is None:
        raise HTTPException(
            status_code=400, detail="Environment not initialised. Call /reset First."
        )

    if env_state["done"]:
        raise HTTPException(
            status_code=400, detail="Episode is done. Call /reset to start a new one."
        )
    
    task = env_state["task"]
    result = task.step(req.action.dict() , env_state["episode"])

    env_state["done"] = result["done"]
    env_state["steps"] += 1

    return {
        "observation": result["observation"],
        "reward": result["reward"],
        "done": result["done"],
        "info": result["info"],
    }


"""
@app.get vs @app.post — GET endpoints don't receive a request body.
 They just return data. POST endpoints receive data and do something with it.
 /state, /tasks, /grader are all reads — no input needed, so GET.
"""

# STATE
@app.get("/state", response_model=StateResponse)
def state():
    if env_state["task"] is None:
        raise HTTPException(
            status_code=400, detail="Environment not initialised. Call /reset First."
        )

    return {
        "observation": env_state["episode"]["observation"],
        "done": env_state["done"],
        "steps": env_state["steps"],
        "task": env_state["task_name"],
    }


# TASKS
@app.get("/tasks")
def list_tasks():
    return {
        "tasks": [
            {
                "name": "easy",
                "difficulty": "easy",
                "description": "Single pod failure, one clear reason",
            },
            {
                "name": "medium",
                "difficulty": "medium",
                "description": "Multiple events find the critical failure",
            },
            {
                "name": "hard",
                "difficulty": "hard",
                "description": "Cascading failures , trace the root cause",
            },
        ]
    }


# GRADER
@app.get("/grader")
def grader():
    if env_state["task"] is None or not env_state["done"]:
        raise HTTPException(status_code=400, detail="No completed episode to grade")

    score = (
        env_state["episode"].get("last_reward", 0.0) if env_state["episode"] else 0.0
    )

    return {
        "task": env_state["task_name"],
        "score": round(score, 4),
        "steps": env_state["steps"],
        "passed": score >= 0.5,
    }


# BASELINE
@app.get("/baseline")
def baseline():
    return {
        "baseline_agent": "naive_generic",
        "scores": {
            "easy": 0.0,
            "medium": 0.0,
            "hard": 0.0,
        },
        "average": 0.0,
    }


# RUN SERVER
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=7860, reload=False)