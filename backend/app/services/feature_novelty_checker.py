
import ast
import re
from pathlib import Path


class FeatureNoveltyChecker:

    STOP_WORDS = {
        "the", "and", "for", "with", "from", "into",
        "that", "this", "when", "where", "will", "should",
        "must", "can", "could", "would", "their", "them",
        "your", "using", "used", "use", "provide", "allow",
        "create", "implement", "introduce", "support", "add",
        "new", "feature", "functionality", "method", "class",
        "function", "command", "commands", "click", "python",
        "test", "tests", "existing", "behavior", "expected",
        "ensure", "update", "modify", "make", "also", "such",
        "both", "each", "same", "optional", "default",
    }

    EXCLUDED_DIRS = {
        ".git", ".venv", "__pycache__", "build", "dist",
    }

    def __init__(self, repository_path: str):
        self.repository_path = Path(repository_path)

        if not self.repository_path.exists():
            raise FileNotFoundError(
                f"Repository not found: {self.repository_path}"
            )

        self.source_files = self._load_files()

    def _extract_terms(self, text: str):

        words = re.findall(
            r"[a-zA-Z_][a-zA-Z0-9_]*",
            str(text).lower(),
        )

        return {
            word for word in words
            if len(word) > 2 and word not in self.STOP_WORDS
        }

    def _load_files(self):

        files = []

        for file_path in self.repository_path.rglob("*.py"):

            relative = file_path.relative_to(
                self.repository_path
            )

            if any(
                part in self.EXCLUDED_DIRS
                for part in relative.parts
            ):
                continue

            try:
                content = file_path.read_text(
                    encoding="utf-8",
                    errors="ignore",
                )

                tree = ast.parse(content)

                symbols = []

                for node in ast.walk(tree):
                    if isinstance(
                        node,
                        (
                            ast.FunctionDef,
                            ast.AsyncFunctionDef,
                            ast.ClassDef,
                        ),
                    ):
                        symbols.append(node.name.lower())

                is_test = (
                    "tests" in relative.parts
                    or file_path.name.startswith("test_")
                )

                files.append({
                    "path": str(relative),
                    "terms": self._extract_terms(content),
                    "symbols": sorted(set(symbols)),
                    "is_test": is_test,
                })

            except (OSError, SyntaxError):
                continue

        return files

    def _get_task_text(self, task):

        requirements = task.get("requirements", [])

        if not isinstance(requirements, list):
            requirements = []

        return " ".join([
            str(task.get("title", "")),
            str(task.get("description", "")),
            " ".join(str(item) for item in requirements),
            str(task.get("expected_behavior", "")),
        ])

    def check_novelty(self, task):

        title = str(task.get("title", ""))
        task_text = self._get_task_text(task)

        task_terms = self._extract_terms(task_text)
        title_terms = self._extract_terms(title)

        matches = []

        for source in self.source_files:

            common_terms = task_terms.intersection(
                source["terms"]
            )

            title_symbol_matches = [
                symbol
                for symbol in source["symbols"]
                if symbol in title_terms
                and len(symbol) >= 8
            ]

            # Ignore weak matches based on only one generic term.
            if len(common_terms) < 2 and not title_symbol_matches:
                continue

            overlap = (
                len(common_terms) / len(task_terms)
                if task_terms else 0
            )

            matches.append({
                "file": source["path"],
                "file_type": (
                    "TEST" if source["is_test"] else "SOURCE"
                ),
                "matched_terms": sorted(common_terms)[:12],
                "matched_symbols": title_symbol_matches,
                "term_overlap": round(overlap, 3),
                "evidence_type": (
                    "IDENTIFIER_MATCH"
                    if title_symbol_matches
                    else "TERM_OVERLAP"
                ),
            })

        matches.sort(
            key=lambda item: (
                bool(item["matched_symbols"]),
                item["term_overlap"],
                len(item["matched_terms"]),
            ),
            reverse=True,
        )

        source_matches = [
            item for item in matches
            if item["file_type"] == "SOURCE"
        ]

        test_matches = [
            item for item in matches
            if item["file_type"] == "TEST"
        ]

        if matches:
            status = "REVIEW_REQUIRED"
            reason = (
                "Related source or test evidence was found. "
                "Inspect the actual behavior before deciding "
                "whether the requested feature already exists."
            )
        else:
            status = "POSSIBLY_NEW"
            reason = (
                "No sufficiently strong lexical evidence was found. "
                "This does not prove that the feature is new."
            )

        return {
            "task_id": task.get("id"),
            "title": title,
            "status": status,
            "source_matches": source_matches[:5],
            "test_matches": test_matches[:5],
            "total_evidence_files": len(matches),
            "manual_review_required": True,
            "reason": reason,
            "note": (
                "This is a lexical evidence retrieval check, "
                "not a semantic proof of feature novelty."
            ),
        }


def create_feature_novelty_checker():

    project_root = Path(__file__).resolve().parents[3]

    repository_path = (
        project_root
        / "generated_tasks"
        / "repositories"
        / "click"
    )

    return FeatureNoveltyChecker(
        str(repository_path)
    )
