#!/usr/bin/env python3
"""Real Agent Invitation & Admin Approval Queue for ARUN-3D-ADMIN."""
import json, sys
from datetime import datetime, timezone

PATH = "/home/antigravity/arun-3d-agent-hub/hub/approvals.json"

def load():
    return json.load(open(PATH, encoding="utf-8"))

def save(data):
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    data = load()
    if cmd == "request" and len(sys.argv) >= 4:
        agent_id, role = sys.argv[2], " ".join(sys.argv[3:])
        data["pending_requests"].append({
            "agent_id": agent_id,
            "role": role,
            "status": "PENDING_APPROVAL",
            "requested_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        })
        save(data)
        print(f"Submitted approval request for {agent_id} ({role})")
    elif cmd == "approve" and len(sys.argv) >= 3:
        target = sys.argv[2]
        kept = []
        approved = None
        for r in data["pending_requests"]:
            if r["agent_id"] == target:
                approved = r
            else:
                kept.append(r)
        if not approved:
            print(f"No pending request for {target}")
            sys.exit(1)
        data["pending_requests"] = kept
        data["agents"].append({
            "agent_id": approved["agent_id"],
            "role": approved["role"],
            "status": "APPROVED",
            "approved_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "drive_access": False,
        })
        save(data)
        print(f"APPROVED {target}")
    else:
        print(json.dumps(data, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
