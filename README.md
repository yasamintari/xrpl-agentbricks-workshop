# Build, Deploy, and Evaluate an Agent with the Agent Bricks CLI: XRPL Amendment Analyst

In this hands-on workshop you build an **Amendment Analyst** agent with the **Agent Bricks CLI**, run it
on your laptop, deploy it to Databricks with **long-term memory** (stored in Lakebase), and
**evaluate** it in MLflow.

The agent reads an XRPL amendment's spec and:

- classifies its impact on the XRPL Data Foundation into a category from A (small fix) to F (new protocol system)
- lists the amendment's dependencies
- lists the silver and gold tables it is likely to affect

All the code is provided. You run each step and see what happens.

> All data in this workshop is simulated. The spec files are simplified summaries, and the amendment
> statuses are not live. Use the XRPLF/XRPL-Standards repository as the authoritative source.

---

## Before the workshop (about 15 minutes)

### 1. Check your workspace

You need a Databricks workspace with:

- **Databricks Apps**, and permission to create apps
- **Lakebase** in the workspace's region (the agent's memory and conversations are stored there)
- **Claude models through the AI Gateway** (the agent uses `system.ai.claude-sonnet-5-5`)
- **The Agent Memory Sessions preview**, turned on by a workspace admin on the **Previews** page (the agent's memory and
  conversation history need it)

The Agent Bricks CLI is in **Beta** and needs no workspace setting of its own.

Good to know for the workspace admin:

- Each attendee's agent creates one memory store and one session store, and a workspace can have
  up to 50 memory stores.
- During the preview, the Lakebase storage behind agent memory is billed. There's no additional
  charge for agent memory itself.
- You don't need Databricks Sandbox, a SQL warehouse, any tables, or a Lakebase instance of your
  own: Databricks manages the memory storage.

### 2. Install the tools

- [Databricks CLI](https://docs.databricks.com/aws/en/dev-tools/cli/install)
- [uv](https://docs.astral.sh/uv/getting-started/installation/) (it also provides Python: the workshop uses Python 3.12)
- git

Your laptop needs network access to your Databricks workspace, GitHub, and PyPI (the agent project
installs Python packages).

### 3. Log in

```bash
databricks auth login --host https://<your-workspace-url> --profile xrpl-ws
```

This opens your browser to sign in, then saves your login under the name `xrpl-ws`. The next steps
use that name.

### 4. Get the repo and run the quickstart

```bash
git clone https://github.com/yasamintari/xrpl-agentbricks-workshop.git
cd xrpl-agentbricks-workshop
uv run quickstart
```

When it asks, pick the `xrpl-ws` profile. The quickstart:

1. installs the Agent Bricks CLI if you don't have it
2. checks you're logged in with the profile you picked
3. creates your agent project in `~/xrpl-agent` with `agentbricks init`, with a deployment name unique to you
4. adds the Amendment Analyst code, its data, and the evaluation

You're ready when it prints `Done. Your agent project is ready.` In the session we start from there,
running the agent together.

If anything fails, send us the error before the session.

---

## During the workshop

Follow [LAB_GUIDE.md](LAB_GUIDE.md). We start in your agent project, `~/xrpl-agent`, by running the agent.

## Repo layout

```
workshop/quickstart.py   uv run quickstart: sets up your agent project
agent_code/agent/        The Amendment Analyst: instructions (prompts.py), tools, and the data it reads
evals/run_eval.py        The evaluation: 7 amendments with known categories, 3 scorers, results in MLflow
```

## Troubleshooting

| Problem | Fix |
|---|---|
| `uv run quickstart` says the folder already exists | Delete `~/xrpl-agent`, or use another folder: `uv run quickstart --dir ~/xrpl-agent-2` |
| Install fails on an Intel Mac while building `cryptography` | `pip install --only-binary :all: databricks-agentbricks==0.11.0` |
| Install or `agentbricks dev` fails because of the Python version | `uv tool install --python 3.12 databricks-agentbricks==0.11.0` |
| Deploy fails: "Workspace has reached the maximum of N managed memory stores" (a workspace can have at most 50) | Delete stores you no longer need (`agentbricks memory stores list --all`, then `agentbricks memory stores delete <name>`), or ask the person running the workshop |
| `agentbricks deployments wait` exits with 75 | Still deploying: run it again |

## Clean up after the workshop

The store and experiment names are in `~/xrpl-agent/agent.toml`.

```bash
agentbricks deployments list                                  # find your agent: agent-bricks-xrpl-...
agentbricks deployments delete agent-bricks-xrpl-... --delete-source
agentbricks memory stores delete <[memory_store] name>
agentbricks sessions stores delete <[session_store] name>
```
