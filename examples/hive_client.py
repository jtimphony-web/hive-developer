# SPDX-License-Identifier: MIT
"""Run the source checkout without installation; installed users import hive_research_api."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from hive_research_api.client import HiveResearchClient, ClientError, cli

if __name__ == "__main__":
    cli()
