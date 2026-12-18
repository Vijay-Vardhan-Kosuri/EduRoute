"""Developer 1 PR automation script (odd-numbered PRs: 001, 003, ..., 109)."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pr_automation_core import ALL_PRS, run_automation  # noqa: E402

DEV1_PRS = [pr for pr in ALL_PRS if pr.number % 2 == 1]


def main() -> int:
    return run_automation(
        developer_label="Developer 1",
        prs=DEV1_PRS,
        name_env="DEV1_GIT_NAME",
        email_env="DEV1_GIT_EMAIL",
        token_env="DEVELOPER_1_GITHUB_TOKEN",
    )


if __name__ == "__main__":
    raise SystemExit(main())
