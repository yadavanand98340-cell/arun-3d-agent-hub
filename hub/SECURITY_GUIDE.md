# ARUN-3D-ADMIN Zero-Password Security Guide

## 1. NEVER Paste Passwords in Any Chat
- **Rule:** Never type or paste your personal password, Gmail password, or API tokens into any AI chat on any phone or account.
- **How Agents Authenticate Safely:**
  - Agents use your platform's built-in **OAuth / Plugin Connection** (GitHub / Google Drive), NOT passwords in chat.
  - To route an agent to this project from any account, use ONLY the public project tag: **`ARUN-3D-ADMIN`** (never a password).

## 2. How the Admin Website Lock Works Without Chat Passwords
- `website/index.html` checks your password **100% locally inside your own browser** using offline SHA-256.
- Your password is **never sent to any AI chat, server, or GitHub commit**.
- You can change your password anytime directly in `website/index.html` -> **Forgot / Reset Password** using `ARUN-3D-ADMIN` without ever telling any agent what your new password is.

## 3. Subagent Isolation
- All Antigravity subagents (`invoke_subagent`) run with **zero Google Drive access** and **zero credentials** — they only read/write local project files.
