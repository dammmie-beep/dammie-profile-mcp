# dammie-profile-mcp

An MCP server that serves my public professional profile: experience, projects, publications and skills. Once connected, any MCP client (Claude, ChatGPT, Cursor and others) can look up my work directly instead of me pasting my CV.

Built with [FastMCP](https://gofastmcp.com). All the content lives in `profile.json`, so updating the server means editing one file.

## Tools

| Tool | What it returns |
|---|---|
| `get_profile_summary` | Name, headline, location, summary, links |
| `get_experience` | Work history with highlights |
| `list_projects(tag?)` | Projects, optionally filtered by tag (`nlp`, `llm`, `data-quality`, `mlops`, `agents`, ...) |
| `get_project(name)` | Full details for one project (partial names work) |
| `get_publications` | Papers and datasets |
| `get_skills_and_background` | Skills, education, community roles, interests |
| `search_profile(query)` | Keyword search across everything |

Resource: `profile://cv` gives the whole profile as a Markdown CV.

## Run locally

```bash
pip install -r requirements.txt
python tests/test_server.py      # in-memory tests
python server.py                 # serves http://localhost:8000/mcp
```

## Deploy (free) on Prefect Horizon / FastMCP Cloud

1. Push this folder to a public GitHub repo, e.g. `dammmie-beep/dammie-profile-mcp`.
2. Go to <https://horizon.prefect.io> and sign in with GitHub.
3. Pick the repo, set the **entrypoint** to `server.py:mcp`, and click **Deploy**.
4. Copy your URL. It looks like `https://<your-server-name>.fastmcp.app/mcp`.

If Horizon turns on authentication for the server, Claude will ask you to sign in when you connect. That's fine for personal use. If you want anyone to be able to query it (for example, a recruiter's AI), make the server public in Horizon's settings.

**Alternative: Render.** Create a new Web Service from the repo, with build command `pip install -r requirements.txt` and start command `python server.py`. Render sets `PORT` for you. Your URL is `https://<service>.onrender.com/mcp`. Free instances sleep when idle, so the first request after a while can be slow.

## Connect it to Claude

Go to **Customize → Connectors → Add custom connector**, paste the `/mcp` URL, and click Add. Then turn it on in a chat from **+ → Connectors**.

## Privacy

Everything in `profile.json` is readable by anyone who reaches the server. Keep it to what you'd put on a public CV, and never add phone numbers, an address, salary or ID numbers.
