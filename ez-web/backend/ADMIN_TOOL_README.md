# Local Admin Tool

A **desktop-only** admin UI for ez-web. It does **not** run on the web and is not exposed to the network.

## What it does

- **View users** – list all users (email, admin flag)
- **Edit custom columns** – select a user and add/edit/remove key–label pairs (misc columns between Email and Source)
- **Create user** – add a new user (email, password, plan, admin checkbox)

Uses the **same database** as the web app (via `.env` / `config`). No Flask server needed when using this tool.

## How to run

From the **backend** folder:

```bash
cd backend
python admin_tool.py
```

On Linux, if you get "No module named '_tkinter'":

```bash
sudo apt install python3-tk
```

Then run again: `python admin_tool.py`.

## Security

- Runs only on your machine (Tkinter window).
- No HTTP server; not reachable from the network.
- Reads/writes the same DB as the web app, so use on a machine that already has safe DB access (e.g. your dev machine or a secure admin workstation).
