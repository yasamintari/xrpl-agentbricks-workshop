"""Evaluate the Amendment Analyst on amendments whose correct category is known.

Run from your agent project folder:

    uv run python evals/run_eval.py

It runs the agent on each amendment, scores every answer, and logs the results to an MLflow
experiment in your workspace (the link is printed at the end).

Scorers:
  correct_category   our own check: does the CATEGORY line match the known answer?
  cites_spec         LLM judge: is the classification justified by specific changes in the spec?
  lists_dependencies LLM judge: does the answer list the amendment's dependencies (or say none)?
"""

import asyncio
import os
import re
import sys
import uuid
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT))
os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")

from dotenv import load_dotenv  # noqa: E402

load_dotenv(PROJECT / ".env")

import mlflow  # noqa: E402
from databricks.sdk import WorkspaceClient  # noqa: E402
from mlflow.genai.scorers import Guidelines, scorer  # noqa: E402

from agent import agent as analyst  # noqa: E402
from databricks_agentkit.langgraph import thread_config  # noqa: E402

# The evaluation set: one question per amendment, with the category the team agrees is right.
EVAL_SET = [
    ("fixAMMClawbackRounding", "A"),
    ("fixIncludeKeyletFields", "B"),
    ("DID", "C"),
    ("TokenEscrow", "D"),
    ("AMMClawback", "D"),
    ("SingleAssetVault", "E"),
    ("LendingProtocol", "F"),
]


def _text(message) -> str:
    content = getattr(message, "content", message)
    if isinstance(content, list):
        return "\n".join(b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text")
    return str(content)


async def _ask(question: str) -> str:
    graph = await analyst.create_agent_graph("eval")
    config = thread_config(str(uuid.uuid4()), "eval")  # a fresh conversation for every question
    result = await graph.ainvoke({"messages": [{"role": "user", "content": question}]}, config=config)
    return _text(result["messages"][-1])


def predict_fn(question: str) -> str:
    return asyncio.run(_ask(question))


@scorer
def correct_category(outputs: str, expectations: dict) -> bool:
    """True when the answer's CATEGORY line matches the known category."""
    found = re.findall(r"CATEGORY:\s*\**\s*([A-F])", outputs or "")
    return bool(found) and found[-1] == expectations["category"]


cites_spec = Guidelines(
    name="cites_spec",
    guidelines="The response justifies its category by naming specific changes the amendment makes "
               "(transactions, ledger objects, or fields), not by general statements.",
)
lists_dependencies = Guidelines(
    name="lists_dependencies",
    guidelines="The response lists the amendment's dependencies on other amendments, or clearly "
               "states that it has none.",
)


def main() -> None:
    mlflow.set_tracking_uri("databricks")
    me = WorkspaceClient().current_user.me().user_name
    experiment = mlflow.set_experiment(f"/Users/{me}/xrpl-amendment-analyst-evals")

    data = [
        {"inputs": {"question": f"Triage the {name} amendment."}, "expectations": {"category": category}}
        for name, category in EVAL_SET
    ]
    print(f"Evaluating the Amendment Analyst on {len(data)} amendments (about 1-2 minutes)...")
    result = mlflow.genai.evaluate(
        data=data, predict_fn=predict_fn, scorers=[correct_category, cites_spec, lists_dependencies]
    )

    print("\nResults (share of answers that passed):")
    for key, value in sorted(result.metrics.items()):
        if key.endswith("/mean"):
            print(f"  {key.removesuffix('/mean'):<20} {value:.0%}")
    host = WorkspaceClient().config.host.rstrip("/")
    print(f"\nOpen the run in MLflow: {host}/ml/experiments/{experiment.experiment_id}/evaluation-runs?selectedRunUuid={result.run_id}")


if __name__ == "__main__":
    main()
