import os

MODEL = os.environ.get("BICHO_MODEL", "moonshotai/Kimi-K3.1-Pro")

def parametros_modelo():
    if MODEL == "moonshotai/Kimi-K3.1-Pro":
        return {"extra_body": {"reasoning_effort": "low"}}
    return {}
