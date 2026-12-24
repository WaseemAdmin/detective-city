"""Offline evidence for the interrupted DC023 A attempt. No UE, network or retry path."""
from hashlib import sha256
from pathlib import Path

STAGE = Path("C:/Hackathon/DC023/Stage")
BASELINE = {
    "DanielStage.uproject": "8cd8a7493cb02c3716fa8aab94ddb636b8c55cb455832bdf166566b9e7508eff",
    "Content/Characters/Daniel.uasset": "34bdf397fe6c4d9e9431db91f371ffa5d7e03b2c4bebee28b2547e565a67f423",
    "AutoRig.started": "d71487455fe8ca4aa371ac726af88f7d66be4f888182c41761adcae7e642fa0b",
    "Creator.log": "a777396f7df24f5542c4942ea8cbbe379334ec4f2a78ef0c3e10d15eae4c44d0",
}
EVENTS = {
    "editable": "LogPython: DC023 saved editable Bruce copy /Game/Characters/Daniel SHA256 ",
    "rig_attempt": "Requesting Auto-Rigging for Daniel.",
    "device_flow": "ContinueLogin FDeviceCodeContinuation",
    "pending": "authorization_pending",
    "rig_saved": "LogPython: DC023 face rigged /Game/Characters/Daniel SHA256 ",
    "texture_attempt": "LogPython: DC023 requesting TextureSources",
    "textures_saved": "LogPython: DC023 texture sources ready",
    "assembly_saved": "LogPython: DC023 optimized build ready",
}


def markers(data):
    """Return only line numbers for fixed event names. Never print private log text."""
    events = {name: [] for name in EVENTS}
    for number, line in enumerate(data.splitlines(), 1):
        for name, marker in EVENTS.items():
            if marker.encode() in line:
                events[name].append(number)
    return events


def inspect():
    for name, expected in BASELINE.items():
        payload = (STAGE / name).read_bytes()
        if sha256(payload).hexdigest() != expected:
            raise ValueError(f"Changed evidence: {name}")
        if name == "Creator.log":
            events = markers(payload)
    for name in ("TextureSources.started", "Content/MetaHumans/Daniel/BP_Daniel.uasset"):
        if (STAGE / name).exists():
            raise ValueError(f"Additional state: {name}")
    return events


def report():
    print("HOLD for reconciliation. No retry authorization.")
    try:
        events = inspect()
    except (OSError, ValueError):
        print("Evidence missing or changed. Inspect the new state privately.")
        return 2
    print("Four original hashes match. Original Creator.log line numbers follow.")
    for key, numbers in events.items():
        print(key, numbers)
    print("Transport may precede login. Service acceptance and completion unconfirmed.")
    return 0  # Successful evidence check only.


if __name__ == "__main__":
    raise SystemExit(report())
