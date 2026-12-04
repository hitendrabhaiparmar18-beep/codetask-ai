
import re
from pathlib import Path

from git import Repo


# Only the three hackathon-approved repositories
ALLOWED_REPOSITORIES = {
    "click": "https://github.com/pallets/click.git",
    "zod": "https://github.com/colinhacks/zod.git",
    "jsoncpp": "https://github.com/open-source-parsers/jsoncpp.git",
}

# Project root / generated repository workspace
WORKSPACE_DIR = Path(__file__).resolve().parents[3] / "generated_tasks" / "repositories"


def clone_repository(repository_name: str, baseline_commit: str):
    name = repository_name.lower().strip()

    if name not in ALLOWED_REPOSITORIES:
        raise ValueError("Repository is not allowed for this hackathon.")

    if not re.fullmatch(r"[0-9a-fA-F]{40}|[0-9a-fA-F]{64}", baseline_commit):
        raise ValueError("A valid full commit SHA is required.")

    WORKSPACE_DIR.mkdir(parents=True, exist_ok=True)

    target_dir = WORKSPACE_DIR / name

    if target_dir.exists():
        raise FileExistsError(
            f"Repository already exists: {target_dir}"
        )

    repo = Repo.clone_from(
        ALLOWED_REPOSITORIES[name],
        target_dir,
        multi_options=["--no-checkout"],
    )

    repo.git.checkout(baseline_commit)

    actual_commit = repo.head.commit.hexsha

    if actual_commit.lower() != baseline_commit.lower():
        raise RuntimeError("Baseline commit verification failed.")

    return {
        "success": True,
        "repository": name,
        "baseline_commit": actual_commit,
        "local_path": str(target_dir),
    }
