"""Workshop quickstart: `uv run quickstart`

Sets up everything you need for the labs, in one step:
  1. checks the Databricks CLI and installs the Agent Bricks CLI if it's missing
  2. picks your Databricks profile and checks you're logged in
  3. creates your agent project with `agentbricks init` (with a deployment name unique to you)
  4. adds the Amendment Analyst code, its data, and the evaluation

Options:
  --profile NAME   the Databricks profile to use (otherwise you're asked to pick one)
  --dir PATH       where to create the agent project (default: ~/xrpl-agent)
"""

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
AGENTBRICKS_VERSION = "0.11.0"


def step(msg: str) -> None:
    print(f"\n==> {msg}")


def fail(msg: str) -> None:
    print(f"\nError: {msg}", file=sys.stderr)
    sys.exit(1)


def run(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, text=True, **kw)


def check_tools() -> None:
    step("Checking tools")
    if not shutil.which("databricks"):
        fail("the Databricks CLI isn't installed: https://docs.databricks.com/aws/en/dev-tools/cli/install")
    print("  Databricks CLI: found")
    if not shutil.which("agentbricks"):
        print(f"  Agent Bricks CLI: not found, installing databricks-agentbricks=={AGENTBRICKS_VERSION}")
        # Databricks recommends Python 3.12 for the Agent Bricks CLI and the projects it creates.
        if run(["uv", "tool", "install", "--python", "3.12", f"databricks-agentbricks=={AGENTBRICKS_VERSION}"]).returncode != 0:
            fail(f"couldn't install the Agent Bricks CLI. Try: uv tool install --python 3.12 databricks-agentbricks=={AGENTBRICKS_VERSION}")
        if not shutil.which("agentbricks"):
            fail("installed the Agent Bricks CLI, but it isn't on your PATH. Run `uv tool update-shell`, open a new terminal, and rerun.")
    version = run(["agentbricks", "--version"], capture_output=True).stdout.strip()
    print(f"  Agent Bricks CLI: {version}")


def pick_profile(profile: str | None) -> str:
    step("Choosing your Databricks profile")
    if profile:
        return profile
    out = run(["databricks", "auth", "profiles", "-o", "json"], capture_output=True).stdout
    try:
        profiles = [p["name"] for p in json.loads(out).get("profiles", [])]
    except json.JSONDecodeError:
        profiles = []
    if not profiles:
        fail("no Databricks profiles found. Run: databricks auth login --host https://<your-workspace-url> --profile xrpl-ws")
    for i, name in enumerate(profiles, 1):
        print(f"  {i}. {name}")
    choice = input("  Pick a profile (number or name): ").strip()
    if choice.isdigit() and 1 <= int(choice) <= len(profiles):
        return profiles[int(choice) - 1]
    if choice in profiles:
        return choice
    fail(f"{choice!r} isn't one of the profiles above")


def current_user(profile: str) -> str:
    res = run(["databricks", "current-user", "me", "--profile", profile, "-o", "json"], capture_output=True)
    if res.returncode != 0:
        fail(f"you're not logged in with profile {profile!r}. Run: databricks auth login --profile {profile}")
    return json.loads(res.stdout)["userName"]


def unique_name(user: str) -> str:
    """xrpl-<first letters of your user name>-<short hash of your login>: unique per person, at most 17 characters."""
    user = user.lower()
    prefix = re.sub(r"[^a-z0-9]", "", user.split("@")[0])[:7] or "user"
    return f"xrpl-{prefix}-{hashlib.sha1(user.encode()).hexdigest()[:4]}"


def main() -> None:
    sys.stdout.reconfigure(line_buffering=True)  # keep our messages in order with the CLI's output
    parser = argparse.ArgumentParser(description="Set up the Agent Bricks workshop agent project.")
    parser.add_argument("--profile", help="Databricks profile to use")
    parser.add_argument("--dir", default=str(Path.home() / "xrpl-agent"), help="where to create the agent project")
    args = parser.parse_args()
    project = Path(args.dir).expanduser()

    check_tools()
    profile = pick_profile(args.profile)
    user = current_user(profile)
    print(f"  Profile {profile}: logged in as {user}")

    step(f"Making {profile} the Agent Bricks CLI's default profile")
    if run(["agentbricks", "login", "--profile", profile]).returncode != 0:
        fail(f"agentbricks login failed. Try: databricks auth login --profile {profile}")

    if project.exists():
        fail(f"{project} already exists. Delete it, or pass another folder with --dir.")
    name = unique_name(user)
    step(f"Creating your agent project in {project} (deployment name: {name})")
    if run(["agentbricks", "init", "--framework", "langgraph", "--name", name, "--profile", profile, str(project)]).returncode != 0:
        fail("agentbricks init failed (see the output above)")

    step("Adding the Amendment Analyst code, data, and evaluation")
    src = REPO / "agent_code" / "agent"
    for f in ("agent.py", "prompts.py"):
        shutil.copy2(src / f, project / "agent" / f)
    shutil.copy2(src / "tools" / "amendments.py", project / "agent" / "tools" / "amendments.py")
    for sample in ("sample_tool.py", "send_message.py"):  # the template's example tools
        (project / "agent" / "tools" / sample).unlink(missing_ok=True)
    shutil.copytree(src / "data", project / "agent" / "data", dirs_exist_ok=True)
    (project / "evals").mkdir(exist_ok=True)
    shutil.copy2(REPO / "evals" / "run_eval.py", project / "evals" / "run_eval.py")

    print(f"""
Done. Your agent project is ready.

  cd {project}
  agentbricks dev          # run the agent on your laptop: http://localhost:8000
""")


if __name__ == "__main__":
    main()
