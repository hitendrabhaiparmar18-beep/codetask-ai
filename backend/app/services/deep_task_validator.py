
import ast
import re
from pathlib import Path


class DeepTaskValidator:

    EXCLUDED_DIRS = {
        ".git",
        ".venv",
        "__pycache__",
        "build",
        "dist",
    }

    STOP_WORDS = {
        "the", "and", "for", "with", "from", "that",
        "this", "into", "when", "should", "must",
        "click", "feature", "support", "new", "add",
        "create", "implement", "provide", "using",
        "class", "function", "method", "command",
        "option", "context", "group", "help",
        "import", "environment", "list", "custom",
        "allow", "enable", "make", "user", "value",
        "return", "also", "each", "per", "via",
    }

    def __init__(self, repository_path: str):
        self.repository_path = Path(repository_path)

        if not self.repository_path.exists():
            raise FileNotFoundError(
                f"Repository not found: {self.repository_path}"
            )

        self.source_index = self._scan_repository()

    def _extract_terms(self, text: str):
        words = re.findall(
            r"[a-zA-Z_][a-zA-Z0-9_]*",
            text.lower(),
        )

        return {
            word for word in words
            if len(word) > 2 and word not in self.STOP_WORDS
        }

    def _scan_repository(self):
        files = []

        for file_path in self.repository_path.rglob("*.py"):
            relative_path = file_path.relative_to(
                self.repository_path
            )

            if any(
                part in self.EXCLUDED_DIRS
                for part in relative_path.parts
            ):
                continue

            is_test = (
                "tests" in relative_path.parts
                or file_path.name.startswith("test_")
            )

            try:
                content = file_path.read_text(
                    encoding="utf-8",
                    errors="ignore",
                )

                tree = ast.parse(content)

                symbols = []
                test_functions = []

                for node in ast.walk(tree):

                    if isinstance(
                        node,
                        (
                            ast.FunctionDef,
                            ast.AsyncFunctionDef,
                            ast.ClassDef,
                        ),
                    ):
                        name = node.name.lower()
                        symbols.append(name)

                        if (
                            is_test
                            and name.startswith("test_")
                        ):
                            test_functions.append(name)

                files.append({
                    "path": str(relative_path),
                    "content": content.lower(),
                    "symbols": sorted(set(symbols)),
                    "test_functions": sorted(
                        set(test_functions)
                    ),
                    "is_test": is_test,
                })

            except (OSError, SyntaxError):
                continue

        return files

    def validate_task(self, task: dict):

        title = str(task.get("title", ""))
        description = str(task.get("description", ""))

        requirements = task.get("requirements", [])

        if not isinstance(requirements, list):
            requirements = []

        task_text = " ".join([
            title,
            description,
            " ".join(str(item) for item in requirements),
            str(task.get("expected_behavior", "")),
        ])

        task_terms = self._extract_terms(task_text)
        title_terms = self._extract_terms(title)

        source_matches = []
        test_matches = []

        for file_info in self.source_index:

            if file_info["is_test"]:
                # Match test names separately.
                test_name_matches = []

                for test_name in file_info["test_functions"]:
                    test_terms = self._extract_terms(test_name)

                    common = title_terms.intersection(
                        test_terms
                    )

                    if len(common) >= 2:
                        test_name_matches.append({
                            "test_function": test_name,
                            "matched_terms": sorted(common),
                        })

                if test_name_matches:
                    test_matches.append({
                        "file": file_info["path"],
                        "matching_tests": test_name_matches[:5],
                    })

                continue

            # Search source files using meaningful terms.
            file_terms = self._extract_terms(
                file_info["content"]
            )

            common_terms = task_terms.intersection(
                file_terms
            )

            symbol_matches = []

            for symbol in file_info["symbols"]:
                symbol_terms = self._extract_terms(symbol)

                # A single generic word is not strong evidence.
                if (
                    len(symbol_terms) >= 2
                    and symbol_terms.issubset(title_terms)
                ):
                    symbol_matches.append(symbol)

            if not common_terms and not symbol_matches:
                continue

            source_matches.append({
                "file": file_info["path"],
                "matched_terms": sorted(common_terms)[:10],
                "matched_symbols": symbol_matches[:5],
            })

        # Rank evidence by meaningful overlap.
        source_matches.sort(
            key=lambda item: (
                len(item["matched_symbols"]) * 3
                + len(item["matched_terms"])
            ),
            reverse=True,
        )

        if source_matches or test_matches:
            status = "REVIEW_REQUIRED"
            reason = (
                "Related source or test evidence was found, "
                "but keyword matching cannot confirm that "
                "the requested behavior already exists."
            )
        else:
            status = "INSUFFICIENT_EVIDENCE"
            reason = (
                "No strong matching source or test evidence "
                "was found. This does not prove that the "
                "feature is new."
            )

        return {
            "task_id": task.get("id"),
            "title": title,
            "status": status,
            "source_evidence": source_matches[:5],
            "test_evidence": test_matches[:5],
            "manual_review_required": True,
            "reason": reason,
            "note": (
                "This is a heuristic evidence search, not "
                "a behavioral verification. Review the "
                "actual implementation and tests manually."
            ),
        }

    def validate_tasks(self, tasks: list):

        reports = [
            self.validate_task(task)
            for task in tasks
        ]

        return {
            "total_tasks": len(reports),
            "possibly_existing": sum(
                item["status"] == "POSSIBLY_EXISTING"
                for item in reports
            ),
            "review_required": sum(
                item["status"] == "REVIEW_REQUIRED"
                for item in reports
            ),
            "insufficient_evidence": sum(
                item["status"] == "INSUFFICIENT_EVIDENCE"
                for item in reports
            ),
            "manual_review_required": True,
            "reports": reports,
        }


def create_deep_task_validator():

    project_root = Path(__file__).resolve().parents[3]

    repository_path = (
        project_root
        / "generated_tasks"
        / "repositories"
        / "click"
    )

    return DeepTaskValidator(str(repository_path))
