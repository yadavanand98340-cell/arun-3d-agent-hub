# ARUN-3D-ADMIN — Private Multi-Agent & Multi-Project Hub

**Admin:** `ARUN YADAV` (`ARUN-3D-ADMIN`)  
**Security:** Private repository. Subagents work strictly on local files with **zero Google Drive access**.

## Structure
- `website/index.html` — Password-locked (`SHA-256`, `noindex, nofollow`) Admin Hub + YouTube Content Studio.
- `hub/agent_hub.py` — Scans real local build/render state across all 29 parts (zero fake data).
- `hub/approvals.json` & `hub/approve_agent.py` — Agent invitation & Admin approval queue.
- `hub/projects.json` & `hub/project_manager.py` — Universal multi-project registry (supports any project type).
- `hub/build_hindi_part.py` — 9:16 portrait builder with anti-crop `two`-shot framing, >2.4s splitting, and 0-repeat `PART_VERIFY`.
- `cartoonstory/` & `extra-floor-hindi/` — Complete 3D CartoonStory engine scripts, style specs, story, and patched Whisper timings.
