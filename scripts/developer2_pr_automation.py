"""Developer 2 PR automation script (even-numbered PRs: 002, 004, ..., 110)."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pr_automation_core import ALL_PRS, run_automation  # noqa: E402

DEV2_PRS = [pr for pr in ALL_PRS if pr.number % 2 == 0]


def main() -> int:
    return run_automation(
        developer_label="Developer 2",
        prs=DEV2_PRS,
        name_env="DEV2_GIT_NAME",
        email_env="DEV2_GIT_EMAIL",
        token_env="DEVELOPER_2_GITHUB_TOKEN",
    )


if __name__ == "__main__":
    raise SystemExit(main())
