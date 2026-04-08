import random

HARD_SCENARIOS = [
    {
        "log": """
LAST SEEN   TYPE      REASON              OBJECT                                MESSAGE
2m          Normal    Scheduled           pod/api-7d9f6c8d9f-abc12              Successfully assigned default/api-7d9f6c8d9f-abc12 to node-2
110s        Warning   NodeNotReady        node/node-2                           Node node-2 status is now: NodeNotReady
108s        Warning   NodeLost            pod/api-7d9f6c8d9f-abc12              Node node-2 is not reachable
105s        Normal    TaintManagerEviction pod/api-7d9f6c8d9f-abc12             Marking for deletion Pod default/api-7d9f6c8d9f-abc12
95s         Warning   FailedScheduling    pod/api-7d9f6c8d9f-ghi56              0/3 nodes available: 1 node(s) NotReady, 2 node(s) had taints
85s         Warning   FailedCreate        replicaset/api-7d9f6c8d9f             Error creating: pods exceeded quota
80s         Warning   Unhealthy           service/api-service                   no endpoints available for service api-service
70s         Warning   DNSConfigForming    pod/api-7d9f6c8d9f-xyz12              Search Line limits exceeded (DISTRACTOR)
65s         Warning   FailedMount         pod/worker-6c8d9f7fgh-aaa11           Unable to mount volumes: timeout (DISTRACTOR)
50s         Warning   ServiceDown         service/api-service                   Service has no active endpoints; traffic is dropped
""",
        "error_type": "NodeNotReadyCascade",
        "root_cause": "node-2 went NotReady causing all pods on it to be evicted and rescheduled, but remaining nodes had taints and insufficient resources so new pods could not schedule, resulting in service downtime",
        "suggested_fix": "Investigate why node-2 went NotReady — check kubelet logs and node health. Remove taints on remaining nodes or add more capacity so evicted pods can reschedule.",
        "trap_keyword": "dns",
        "keywords": {
            "error_type": ["nodenotready", "cascade", "node", "notready"],
            "root_cause": ["node-2", "notready", "evicted", "taint", "reschedule", "pods"],
            "fix": ["node-2", "kubelet", "notready", "taint", "capacity", "reschedule"],
        },
    },
]

class HardTask:
    difficulty = "hard"
    description = "Cascading failures with misleading distractors. Find the root cause that started the chain."

    def reset(self) -> dict:
        scenario = random.choice(HARD_SCENARIOS)
        return {
            "scenario": scenario,
            "observation": {
                "log": scenario["log"].strip(),
                "instructions": "This log shows a cascading failure. Many errors are symptoms not causes. Find what triggered the cascade. Identify: (1) error_type, (2) root_cause, (3) suggested_fix.",
                "difficulty": "hard",
                "hint": "Follow the timeline. What failed first?",
            },
            "last_reward": 0.0,
        }

    def step(self, action: dict, episode: dict) -> dict:
        scenario = episode["scenario"]

        def keyword_score(response: str, keywords: list) -> float:
            response_lower = response.lower()
            hits = sum(1 for kw in keywords if kw.lower() in response_lower)
            return hits / len(keywords)

        et_score = keyword_score(action.get("error_type", ""), scenario["keywords"]["error_type"])
        rc_score = keyword_score(action.get("root_cause", ""), scenario["keywords"]["root_cause"])
        fix_score = keyword_score(action.get("suggested_fix", ""), scenario["keywords"]["fix"])

        reward = round((et_score * 0.25) + (rc_score * 0.4) + (fix_score * 0.35), 4)

        # Trap penalty
        trap = scenario.get("trap_keyword", "")
        combined = (action.get("root_cause", "") + action.get("suggested_fix", "")).lower()
        if trap and trap.lower() in combined:
            reward = max(0.0, round(reward - 0.25, 4))

        episode["last_reward"] = reward

        return {
            "observation": episode["observation"],
            "reward": reward,
            "done": True,
            "info": {
                "breakdown": {
                    "error_type_score": round(et_score * 0.25, 4),
                    "root_cause_score": round(rc_score * 0.4, 4),
                    "suggested_fix_score": round(fix_score * 0.35, 4),
                },
                "trap_keyword": trap,
                "expected_error_type": scenario["error_type"],
                "expected_root_cause": scenario["root_cause"],
                "expected_fix": scenario["suggested_fix"],
            },
        }