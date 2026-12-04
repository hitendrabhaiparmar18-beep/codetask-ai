
import re
from pathlib import Path


class TaskValidator:

    def __init__(self, repository_path: str):
        self.repository_path = Path(repository_path)

        if not self.repository_path.exists():
            raise FileNotFoundError(
                f"Repository not found: {self.repository_path}"
            )

        self.source_files = self._load_source_files()

    def _load_source_files(self):
        """Read Python source files, excluding tests and generated files."""

        files = []

        excluded_dirs = {
            ".git",
            ".venv",
            "__pycache__",
            "build",
            "dist",
        }

        for file_path in self.repository_path.rglob("*.py"):
            relative = file_path.relative_to(self.repository_path)

            if any(part in excluded_dirs for part in relative.parts):
                continue

            if "tests" in relative.parts or file_path.name.startswith("test_"):
                continue

            try:
                content = file_path.read_text(
                    encoding="utf-8",
                    errors="ignore",
                )

                files.append({
                    "path": str(relative),
                    "content": content,
                })

            except OSError:
                continue

        return files

    def validate_task(self, task: dict):
        """Perform basic source-code and task-quality checks."""

        title = str(task.get("title", ""))
        description = str(task.get("description", ""))

        combined_text = f"{title} {description}".lower()

        bug_keywords = [
            "fix bug",
            "bug fix",
            "resolve bug",
            "fix broken",
            "repair defect",
        ]

        is_bug_task = any(
            keyword in combined_text
            for keyword in bug_keywords
        )

        search_terms = re.findall(
            r"[a-zA-Z_][a-zA-Z0-9_]{3,}",
            title + " " + description,
        )

        search_terms = list(dict.fromkeys(
            term.lower() for term in search_terms
        ))

        matches = []

        for source in self.source_files:
            content = source["content"].lower()

            matched_terms = [
                term for term in search_terms
                if term in content
            ]

            if matched_terms:
                matches.append({
                    "file": source["path"],
                    "matched_terms": matched_terms[:10],
                })

        return {
            "task_id": task.get("id"),
            "title": title,
            "is_bug_task": is_bug_task,
            "source_matches": matches[:10],
            "manual_review_required": True,
            "status": "REVIEW_REQUIRED",
        }


def create_task_validator():
    project_root = Path(__file__).resolve().parents[3]

    repository_path = (
        project_root
        / "generated_tasks"
        / "repositories"
        / "click"
    )

    return TaskValidator(str(repository_path))
