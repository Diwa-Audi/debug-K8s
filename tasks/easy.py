import random

EASY_SCENARIOS = [
    
    #log : OOMKilled
    {
        "log": """
        2024-03-15 10:01:00 INFO  Pod nginx-deployment-7d9f8b-xk2p1 scheduled on node worker-1
        2024-03-15 10:01:05 INFO  Pulling image nginx:latest
        2024-03-15 10:01:10 INFO  Container started successfully
        2024-03-15 10:04:32 WARN  Memory usage at 90% (450Mi/500Mi)
        2024-03-15 10:05:11 WARN  Memory usage at 95% (475Mi/500Mi)
        2024-03-15 10:05:44 ERROR OOMKilled: container exceeded memory limit of 500Mi
        2024-03-15 10:05:44 INFO  Pod nginx-deployment-7d9f8b-xk2p1 terminated
        2024-03-15 10:05:45 INFO  Restarting pod (restartCount=3)
    """,
        "error_type": "OOMKilled",
        "root_cause": "Container exceeded its memory limit of 500Mi and was killed by the kernel",
        "suggested_fix": "Increase memory limit in the pod spec or optimize the application memory usage",
        "keywords": {
            "error_type": ["oom", "memory", "killed", "oomkilled"],
            "root_cause": ["memory", "limit", "exceeded", "500mi", "kernel"],
            "fix": ["increase", "memory", "limit", "optimize"],
        },
    },
        
    #log : ImagePullBackOff
    {
        "log": """
            2024-03-15 10:02:00 INFO  Pod scheduled on node
            2024-03-15 10:02:03 INFO  Pulling image myapp:v2.5
            2024-03-15 10:02:08 ERROR Failed to pull image: tag v2.5 not found
            2024-03-15 10:02:09 ERROR ImagePullBackOff
            """,
        "error_type": "ImagePullBackOff",
        "root_cause": 'Failed to pull image "repository does not exist or no pull access"',
        "suggested_fix": "Update the image tag in the deployment from myapp:v2.5 to a valid tag that exists in the registry",
        "keywords": {
            "error_type": [
                "myapp:v2.5",
                "image",
                "ImagePullBackOff",
                "Pulling",
                "Failed",
            ],
            "root_cause": [
                "Failed",
                "pull",
                "image",
                "tag",
                "v2.5",
                "not",
                "found",
            ],
            "fix": ["update", "tag", "valid", "registry", "deployment"],
        },
    },

    #CrashLoopBackOff
    {
        "log": """
            Type     Reason     Age                From                                     Message
            ----     ------     ----               ----                                     -------
            Normal   Scheduled  81s                default-scheduler                        Successfully assigned dev-k8sbot-test-pods/pod-crashloopbackoff-liveness-probe-7564df8646-v96tq to gke-gar-3-pool-1-9781becc-bdb3
            Normal   Started    79s                kubelet, gke-gar-3-pool-1-9781becc-bdb3  Started container
            Warning  BackOff    73s (x2 over 74s)  kubelet, gke-gar-3-pool-1-9781becc-bdb3  Back-off restarting failed container
            Warning  Unhealthy  70s (x3 over 76s)  kubelet, gke-gar-3-pool-1-9781becc-bdb3  Liveness probe failed: Get http://10.44.46.9:9999/healthz: dial tcp 10.44.46.9:9999: connect: connection refused
            Normal   Pulling    39s (x3 over 80s)  kubelet, gke-gar-3-pool-1-9781becc-bdb3  pulling image "ubuntu:18.04"
            Normal   Killing    39s                kubelet, gke-gar-3-pool-1-9781becc-bdb3  Killing container with id docker://good-container:Container failed liveness probe.. Container will be killed and recreated.
            Normal   Pulled     38s (x2 over 79s)  kubelet, gke-gar-3-pool-1-9781becc-bdb3  Successfully pulled image "gcr.io/google_containers/echoserver:1.0"
            Normal   Created    38s (x2 over 79s)  kubelet, gke-gar-3-pool-1-9781becc-bdb3  Created container
            Normal   Pulled     38s (x3 over 79s)  kubelet, gke-gar-3-pool-1-9781becc-bdb3  Successfully pulled image "ubuntu:18.04"
            Normal   Created    38s (x3 over 79s)  kubelet, gke-gar-3-pool-1-9781becc-bdb3  Created container
            Normal   Started    38s (x3 over 79s)  kubelet, gke-gar-3-pool-1-9781becc-bdb3  Started container
            Normal   Pulling    38s (x2 over 79s)  kubelet, gke-gar-3-pool-1-9781becc-bdb3  pulling image "gcr.io/google_containers/echoserver:1.0"
        """,
        "error_type": "CrashLoopBackOff",
        "root_cause": "the liveness probe is configured with the wrong port (9999) and the app isn't listening there.",
        "suggested_fix": "Fix the liveness probe port in the YAML from 9999 to the port the application actually listens on.",
        "keywords": {
            "error_type": ["Killing", "container", "Back-off", "probe", "failed"],
            "root_cause": ["connection", "refused", "wrong", "port"],
            "fix": ["fix", "yaml", "port"],
        },
    },
        
]


class EasyTask:
    difficulty = 'easy'
    description= "Single pod failure with one root cause. Identify the error, diagnose it and suggest a fix"

    def reset(self) -> dict: #return type is dict (hint)
        scenario = random.choice(EASY_SCENARIOS)

        return{
            'scenario': scenario,
            'observation': {
                'log' : scenario['log'].strip(),
                'instructions': 'Analyze this Kubernetes event log. Identify : (1) error_type, (2) root_cause, (3) suggested_fix',
                'difficulty':'easy',
            },

            'last_reward':0.0,
        }
    
    def step(self , action :dict , episode :dict ) ->dict:
        scenario = episode['scenario']
        reward = 0.0

        def keyword_score(response : str , keywords : list) -> float:
            response_lower = response.lower()
            hits = sum(1 for kw in keywords if kw.lower() in response_lower)
            return hits/ len(keywords)
        

        et_score = keyword_score(action.get("error_type", ""), scenario["keywords"]["error_type"])
        rc_score = keyword_score(action.get("root_cause", ""), scenario['keywords']['root_cause'])
        fix_score = keyword_score(action.get('suggested_fix', ""), scenario['keywords']['fix'])

        reward = round((et_score*0.3) + (rc_score*0.3) +(fix_score*0.3))
        episode['last_reward'] = reward

        return {
            "observation" : episode['observation'],
            "reward":reward,
            "done":True,
            "info": {
                "breakdown": { 
                    "error_type_score": round(et_score*0.3,4),
                    "root_cause_score":round(rc_score*0.3, 4),
                    "suggested_fix_error": round(fix_score*0.3,4),
                },
                "expected_error_type": scenario["error_type"],
                "expected_root_cause": scenario["root_cause"],
                "expected_fix" : scenario["suggested_fix"],
            }
        }