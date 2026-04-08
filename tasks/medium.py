import random

MEDIUM_SCENARIOS = [

# Scenario 1: CPU Resource Exhaustion
    {
        "log": """
        2024-03-15 10:00:01 WARN  Pod frontend-abc FailedScheduling: 0/3 nodes available: Insufficient cpu
        2024-03-15 10:00:02 WARN  Pod worker-xyz FailedScheduling: 0/3 nodes available: Insufficient cpu
        2024-03-15 10:00:05 WARN  Pod batch-job Evicted: node low on resource: cpu
        2024-03-15 10:00:06 INFO  Pod api-server scheduled successfully on worker-2
        2024-03-15 10:00:10 WARN  Node worker-1 NodeHasInsufficientCPU
        """,
        "error_type": "ResourceExhaustion",
        "root_cause": "Cluster does not have enough CPU resources causing scheduling failures and pod eviction",
        "suggested_fix": "Increase cluster CPU capacity, add more nodes or reduce pod CPU requests",
        "keywords": {
            "error_type": ["cpu", "insufficient", "evicted", "failedscheduling"],
            "root_cause": ["cpu", "cluster", "resource", "insufficient", "scheduling"],
            "fix": ["increase", "cpu", "add", "nodes", "reduce", "requests"],
        },
    },

    # Scenario 2: Memory Pressure
    {
        "log": """
        2024-03-15 11:10:01 WARN  Pod analytics-1 Evicted: node had memory pressure
        2024-03-15 11:10:03 WARN  Pod analytics-2 FailedScheduling: Insufficient memory
        2024-03-15 11:10:05 WARN  Node worker-2 NodeHasMemoryPressure
        2024-03-15 11:10:06 INFO  Pod logging running normally
        2024-03-15 11:10:07 WARN  Pod cache Evicted: memory usage exceeded
        """,
        "error_type": "MemoryPressure",
        "root_cause": "Nodes are under memory pressure leading to pod eviction and scheduling failures",
        "suggested_fix": "Increase node memory or optimize memory usage and adjust resource limits",
        "keywords": {
            "error_type": ["memory", "pressure", "evicted"],
            "root_cause": ["memory", "node", "pressure", "insufficient"],
            "fix": ["increase", "memory", "optimize", "limits"],
        },
    },

    # Scenario 3: Taints + Resource Issue Combined
    {
        "log": """
        2024-03-15 12:20:01 WARN  Pod service-a FailedScheduling: 1 node had taint {node-role.kubernetes.io/master}, 2 Insufficient cpu
        2024-03-15 12:20:02 WARN  Pod service-b FailedScheduling: Insufficient cpu
        2024-03-15 12:20:05 INFO  Pod monitoring scheduled on worker-3
        2024-03-15 12:20:06 WARN  Node worker-1 NodeHasInsufficientCPU
        """,
        "error_type": "SchedulingFailure",
        "root_cause": "Pods cannot be scheduled due to CPU shortage and node taints",
        "suggested_fix": "Add tolerations for taints or increase CPU resources in the cluster",
        "keywords": {
            "error_type": ["failedscheduling", "cpu", "taint"],
            "root_cause": ["cpu", "taint", "scheduling", "node"],
            "fix": ["tolerations", "increase", "cpu", "nodes"],
        },
    },


]

class MediumTask:
    difficulty = 'medium'
    description = "Multiple pods affected with a hidden common root cause. Requires correlating logs."

    def reset(self) -> dict:
        scenario = random.choice(MEDIUM_SCENARIOS)

        return {
            'scenario': scenario,
            'observation': {
                'log': scenario['log'].strip(),
                'instructions': 'Analyze these Kubernetes logs across multiple pods. Identify: (1) error_type, (2) root_cause, (3) suggested_fix',
                'difficulty': 'medium',
            },
            'last_reward': 0.0,
        }

    def step(self, action: dict, episode: dict) -> dict:
        scenario = episode['scenario']
        reward = 0.0

        def keyword_score(response: str, keywords: list) -> float:
            response_lower = response.lower()
            hits = sum(1 for kw in keywords if kw.lower() in response_lower)
            return hits / len(keywords)

        et_score = keyword_score(action.get("error_type", ""), scenario["keywords"]["error_type"])
        rc_score = keyword_score(action.get("root_cause", ""), scenario["keywords"]["root_cause"])
        fix_score = keyword_score(action.get("suggested_fix", ""), scenario["keywords"]["fix"])

        reward = round((et_score * 0.3) + (rc_score * 0.3) + (fix_score * 0.4), 2)
        episode['last_reward'] = reward

        return {
            "observation": episode['observation'],
            "reward": reward,
            "done": True,
            "info": {
                "breakdown": {
                    "error_type_score": round(et_score * 0.3, 4),
                    "root_cause_score": round(rc_score * 0.3, 4),
                    "suggested_fix_score": round(fix_score * 0.4, 4),
                },
                "expected_error_type": scenario["error_type"],
                "expected_root_cause": scenario["root_cause"],
                "expected_fix": scenario["suggested_fix"],
            }
        }
