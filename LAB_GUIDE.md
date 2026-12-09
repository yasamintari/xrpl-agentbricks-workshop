# Lab Guide

| Section | What you do |
|---|---|
| Intro | The problem, the solution, and the architecture |
| Local development | Run the agent on your laptop with the Agent Bricks CLI (no memory yet) |
| Workspace deployment, with memory | Deploy to Databricks, teach it your preference, and see it remembered across sessions |
| Evaluation in MLflow | Score the agent's answers with a code check and LLM judges |

You set up your agent project before the session with `uv run quickstart` (see the README). All
commands below run in that project folder, `~/xrpl-agent`.

**Local vs workspace.** Local development runs the agent on your laptop with `agentbricks dev`. Memory
is off there: the chat UI's Memory pane says "Not connected". Workspace deployment deploys the same
code with `agentbricks deploy`, which creates the agent's memory and session stores in Lakebase.
That's when memory switches on.

---

## Local development

Everything here runs on your laptop. Nothing is deployed yet.

1. **Go to your agent project and look at what's there:**

   ```bash
   cd ~/xrpl-agent
   ```

   | File | What it is |
   |---|---|
   | `agent.toml` | What Databricks creates for the agent when you deploy: memory store, session store, tracing |
   | `agent/prompts.py` | The agent's instructions, including what categories A-F mean |
   | `agent/tools/amendments.py` | Its tools: list amendments, read a spec, list the Data Foundation tables |
   | `agent/agent.py` | The agent itself (from the Agent Bricks template), using the instructions and tools above |
   | `evals/run_eval.py` | The evaluation you run at the end |

2. **Run the agent locally:**

   ```bash
   agentbricks dev
   ```

   Open http://localhost:8000 and ask:

   > Triage the TokenEscrow amendment.

   You should see the agent call `read_amendment_spec`, `list_amendments`, and
   `list_data_foundation_tables`, then answer with category D, its dependencies, and the affected
   tables. It flags `gold_escrows`, which assumes every escrow holds XRP.

3. **Open the Memory pane.** It says "Not connected": memory only works once the agent is on Databricks.

   Stop the local server with Ctrl+C.

---

## Workspace deployment, with memory

1. **Deploy the agent to Databricks:**

   ```bash
   agentbricks deploy
   ```

   It uploads your code, creates the memory and session stores in Lakebase, gives the agent access,
   and starts the app. This takes about 3 minutes, then it prints the app URL. If it times out, run
   `agentbricks deployments wait` (and again if it exits with code 75: still deploying).

2. **Open the app URL** in your browser. It's the same chat UI, now running on Databricks Apps.
   Open the **Memory** pane: it's connected now, and empty.

3. **Teach it your preference.** Ask:

   > Remember this for all my future triages: list the affected gold tables first.

   The agent calls `remember`. The Memory pane now shows the preference, stored in Lakebase.

4. **Start a new session** (Sessions card > new session) and ask:

   > Triage the DID amendment.

   The agent calls `recall` first, and its answer lists the gold tables first. This is a brand-new
   conversation, so the preference came from long-term memory, not the chat history.

5. **Change the preference.** Ask:

   > Actually, change my preference: list the dependencies first instead of the gold tables.

   The agent calls `forget` on the old preference, then `remember` for the new one. The Memory pane
   shows the updated entry.

6. **Check it in another new session.** Start one more session and ask:

   > Triage the SingleAssetVault amendment.

   Dependencies now come first. Memory is kept per user: someone else using the same agent gets
   their own, separate memory.

7. **Open the trace.** In your workspace, go to **Experiments** and open the experiment named in
   `agent.toml` under `[tracing]`. Open the latest trace to see the `recall` call, the tool calls,
   and the model calls in order.

---

## Evaluation in MLflow

1. **Run the evaluation:**

   ```bash
   uv run python evals/run_eval.py
   ```

   It asks the agent about 7 amendments whose correct category is known, scores each answer, and
   logs the results to MLflow. This takes about 1 minute. You should see something like:

   ```
   correct_category    100%
   cites_spec          100%
   lists_dependencies  100%
   ```

   The LLM judges can vary from run to run, usually between 70% and 100%.

   | Scorer | Type | What it checks |
   |---|---|---|
   | `correct_category` | Code | Does the answer's `CATEGORY:` line match the known category? |
   | `cites_spec` | LLM judge | Is the category justified by specific changes in the spec? |
   | `lists_dependencies` | LLM judge | Does the answer list the amendment's dependencies? |

2. **Open the link the script prints.** For each amendment, MLflow shows the question, the agent's
   answer, a pass or fail for each scorer, and the trace behind the answer.

3. **Read a judge's explanation.** Open a row an LLM judge failed, if there is one; otherwise open
   any row. Each judge explains why it passed or failed the answer, which is how you find the
   answers worth a closer look without reading every one.

---

## Where to go from here

- Build your own evaluation set from past amendments and the categories your team assigned.
- Give the agent read access to your real Data Foundation tables through Unity Catalog.
- Add more agents for the rest of the design: an Impact Mapper, a Schema Engineer, and a DQ Validator.
- Trigger the agent from your amendment monitor when an amendment reaches majority.
