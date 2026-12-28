import json

def ingest_benchmark_data(raw_payload: str) -> dict:
    """Ingests and parses benchmark output format for lateralus-lang."""
    if not raw_payload or not raw_payload.strip():
        raise ValueError("Empty benchmark payload provided.")
    data = json.loads(raw_payload)
    if "benchmark" not in data or "score" not in data:
        raise ValueError("Missing required benchmark fields.")
    return data
