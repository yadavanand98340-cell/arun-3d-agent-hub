#!/usr/bin/env python3
"""Central Admin Command & Inter-Agent Message Bus for yadavanand98340-cell/arun-3d-agent-hub."""
import json, sys
from datetime import datetime, timezone

PATH = "/home/antigravity/arun-3d-agent-hub/hub/commands.json"

def main():
    data = json.load(open(PATH, encoding="utf-8"))
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "issue" and len(sys.argv) >= 4:
        target = sys.argv[2]
        text = " ".join(sys.argv[3:])
        cid = f"cmd-{len(data['commands']) + 1:03d}"
        data["commands"].append({
            "id": cid,
            "from": "ARUN YADAV (Admin)",
            "to": target,
            "command": text,
            "status": "ACTIVE",
            "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        })
        json.dump(data, open(PATH, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
        print(f"Issued {cid} -> {target}")
    elif cmd == "msg" and len(sys.argv) >= 5:
        sender, target = sys.argv[2], sys.argv[3]
        text = " ".join(sys.argv[4:])
        data["agent_messages"].append({
            "from": sender,
            "to": target,
            "message": text,
            "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        })
        json.dump(data, open(PATH, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
        print(f"Posted message {sender} -> {target}")
    else:
        print(json.dumps(data, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
