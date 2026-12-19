from dataclasses import dataclass

@dataclass
class DecisionConfig:
    small_file_threshold: int = 5 * 1024 * 1024
    large_file_threshold: int = 50 * 1024 * 1024
    high_access_threshold: float = 70
    low_access_threshold: float = 25
    cache_access_threshold: float = 3
    high_processing_threshold: str = "HIGH"


def decide(inputs: dict, config: DecisionConfig | None = None) -> dict:
    config = config or DecisionConfig()
    size = float(inputs.get("file_size", 0))
    access = float(inputs.get("access_frequency", 0))
    processing = str(inputs.get("processing_requirement", "LOW")).upper()
    local_available = bool(inputs.get("local_storage_available", True))
    latency = float(inputs.get("network_latency", 80))
    bandwidth = float(inputs.get("bandwidth", 100))
    sensitivity = str(inputs.get("sensitivity", "NORMAL")).upper()
    cpu = float(inputs.get("cpu_available", 50))
    memory = float(inputs.get("memory_available", 50))
    repeated_cloud = bool(inputs.get("repeated_cloud_access", False))
    factors = []
    score = 50

    if repeated_cloud or (str(inputs.get("current_location", "")).upper() == "CLOUD" and access >= config.cache_access_threshold):
        factors.append("repeated_cloud_access")
        return {"decision": "CACHE", "reason": "Frequently requested cloud data can be cached locally to reduce repeated transfers and latency.", "score": 88, "decision_score": 88, "factors": factors}

    if processing == config.high_processing_threshold and cpu < 45 and memory < 45 and bandwidth >= 20:
        factors.extend(["high_processing_requirement", "cloud_resources_suitable"])
        return {"decision": "CLOUD_PROCESSING", "reason": "Computationally demanding work with constrained local resources can use simulated cloud processing.", "score": 84, "decision_score": 84, "factors": factors}

    if sensitivity == "HIGH" and not inputs.get("sensitivity_policy_allow_cloud", False):
        factors.append("high_sensitivity_policy")
        return {"decision": "LOCAL", "reason": "High-sensitivity data remains local under the current configurable security policy.", "score": 91, "decision_score": 91, "factors": factors}

    if size <= config.small_file_threshold and access >= config.high_access_threshold and local_available:
        factors.extend(["small_size", "high_access_frequency", "local_storage_available"])
        score = 82
        return {"decision": "LOCAL", "reason": "Small and frequently accessed data is suitable for local storage for faster repeated access.", "score": score, "decision_score": score, "factors": factors}

    if size >= config.large_file_threshold and access <= config.low_access_threshold and (not local_available or latency < 250):
        factors.extend(["large_size", "low_access_frequency", "local_storage_pressure"])
        score = 76 if bandwidth >= 20 else 62
        return {"decision": "CLOUD", "reason": "Large and infrequently accessed data can be moved away from local storage pressure.", "score": score, "decision_score": score, "factors": factors}

    factors.extend(["balanced_workload", "network_latency_observed"])
    if local_available and latency >= 150:
        decision = "LOCAL"
        reason = "The network condition is slower, so retaining the data locally avoids unnecessary transfer latency."
    else:
        decision = "CLOUD"
        reason = "The workload is balanced and available network capacity makes simulated cloud storage reasonable."
    return {"decision": decision, "reason": reason, "score": score, "decision_score": score, "factors": factors}
