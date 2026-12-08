"""Amendment Analyst tools. Every @tool in this package is given to the agent automatically.

The data is simulated and ships with the agent in agent/data/: amendment statuses, simplified XLS
spec summaries, and a catalog of the XRPL Data Foundation tables.
"""

import json
from pathlib import Path

from langchain_core.tools import tool

DATA = Path(__file__).resolve().parent.parent / "data"


@tool
def list_amendments() -> str:
    """List known XRPL amendments with their voting status ('voting', 'majority', or 'enabled')
    and vote percentage. Use the names exactly as listed when reading a spec."""
    return (DATA / "amendments.json").read_text()


@tool
def read_amendment_spec(amendment_name: str) -> str:
    """Read the spec summary of one amendment (for example 'TokenEscrow'): what it changes and what
    it depends on."""
    path = DATA / "specs" / f"{Path(amendment_name).name}.md"
    if not path.exists():
        names = [p.stem for p in sorted((DATA / "specs").glob("*.md"))]
        return f"No spec for {amendment_name!r}. Known amendments: {', '.join(names)}"
    return path.read_text()


@tool
def list_data_foundation_tables() -> str:
    """List the XRPL Data Foundation's silver and gold tables, with what each one holds."""
    return json.dumps(json.loads((DATA / "tables.json").read_text()), indent=1)
