#!/usr/bin/env python3
"""Universal Multi-Project Manager for ARUN-3D-ADMIN Hub."""
import json, os, sys

PATH = "/home/antigravity/arun-3d-agent-hub/hub/projects.json"

def main():
    data = json.load(open(PATH, encoding="utf-8"))
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "create" and len(sys.argv) >= 4:
        slug, ptype = sys.argv[2], sys.argv[3]
        title = " ".join(sys.argv[4:]) if len(sys.argv) > 4 else slug
        if any(p["slug"] == slug for p in data["projects"]):
            print(f"Project {slug} already exists")
            return
        data["projects"].append({
            "slug": slug,
            "title": title,
            "type": ptype,
            "status": "ACTIVE"
        })
        os.makedirs(f"/home/antigravity/arun-3d-agent-hub/projects/{slug}", exist_ok=True)
        with open(PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"Created project {slug} ({title})")
    else:
        print(json.dumps(data, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
