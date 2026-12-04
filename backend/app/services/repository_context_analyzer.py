import ast
import re
from pathlib import Path


class RepositoryContextAnalyzer:
    STOP_WORDS = {
        "the", "and", "for", "with", "from", "that", "this",
        "should", "must", "when", "where", "what", "which",
        "into", "also", "have", "has", "will", "would",
        "could", "user", "users", "support", "feature",
        "click", "command", "option", "parameter",
        "new", "existing", "allow", "provide",
    }

    def __init__(self, repository_path: str):
        self.repository_path = Path(repository_path).resolve()

        if not self.repository_path.exists():
            raise FileNotFoundError(
                f"Repository not found: {self.repository_path}"
            )

    def _read_python_file(self, file_path):
        try:
            content = file_path.read_text(
                encoding="utf-8",
                errors="ignore",
            )
            tree = ast.parse(content)
            return content, tree
        except (OSError, SyntaxError, UnicodeError):
            return None, None

    def _extract_symbols(self, tree):
        functions = []
        classes = []

        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                functions.append({
                    "name": node.name,
                    "line": node.lineno,
                })
            elif isinstance(node, ast.ClassDef):
                classes.append({
                    "name": node.name,
                    "line": node.lineno,
                })

        return functions, classes

    def analyze_repository(self):
        source_files = []
        test_files = []

        excluded_dirs = {
            ".git", ".venv", "__pycache__",
            "build", "dist", ".tox",
        }

        for file_path in sorted(self.repository_path.rglob("*.py")):
            relative_path = file_path.relative_to(
                self.repository_path
            )

            if any(part in excluded_dirs for part in relative_path.parts):
                continue

            normalized = relative_path.as_posix()

            # Only Click implementation files are source context.
            is_click_source = normalized.startswith("src/click/")

            is_test = (
                "tests" in relative_path.parts
                or file_path.name.startswith("test_")
            )

            if not is_click_source and not is_test:
                continue

            content, tree = self._read_python_file(file_path)

            if content is None:
                continue

            functions, classes = self._extract_symbols(tree)

            file_info = {
                "file": normalized,
                "functions": functions[:100],
                "classes": classes[:50],
                "line_count": len(content.splitlines()),
            }

            if is_test:
                test_files.append(file_info)
            elif is_click_source:
                source_files.append(file_info)

        return {
            "repository": "Click",
            "total_source_files": len(source_files),
            "total_test_files": len(test_files),
            "source_files": source_files,
            "test_files": test_files,
        }

    def _task_terms(self, task):
        fields = [
            task.get("title", ""),
            task.get("description", ""),
            task.get("expected_behavior", ""),
        ]

        fields.extend(task.get("requirements", []))

        text = " ".join(str(value) for value in fields).casefold()

        words = re.findall(r"[a-z_]{3,}", text)

        return {
            word for word in words
            if word not in self.STOP_WORDS
        }

    def find_relevant_evidence(self, task, limit=5):
        terms = self._task_terms(task)

        if not terms:
            return {
                "source_evidence": [],
                "test_evidence": [],
                "matched_terms": [],
            }

        source_evidence = []
        test_evidence = []

        for file_path in sorted(self.repository_path.rglob("*.py")):
            relative_path = file_path.relative_to(
                self.repository_path
            )
            normalized = relative_path.as_posix()

            is_source = normalized.startswith("src/click/")
            is_test = (
                "tests" in relative_path.parts
                or file_path.name.startswith("test_")
            )

            if not is_source and not is_test:
                continue

            content, tree = self._read_python_file(file_path)

            if content is None:
                continue

            content_lower = content.casefold()
            matched_terms = [
                term for term in sorted(terms)
                if term in content_lower
            ]

            if not matched_terms:
                continue

            functions, classes = self._extract_symbols(tree)

            # Keep a bounded excerpt around the first matching term.
            lines = content.splitlines()
            matching_line = next(
                (
                    index for index, line in enumerate(lines)
                    if any(term in line.casefold() for term in matched_terms)
                ),
                0,
            )

            start = max(0, matching_line - 8)
            end = min(len(lines), matching_line + 18)

            evidence = {
                "file": normalized,
                "matched_terms": matched_terms[:15],
                "functions": [
                    item["name"] for item in functions[:20]
                ],
                "classes": [
                    item["name"] for item in classes[:10]
                ],
                "excerpt_start_line": start + 1,
                "source_excerpt": "\n".join(lines[start:end]),
            }

            score = len(matched_terms)

            if is_test:
                test_evidence.append((score, evidence))
            else:
                source_evidence.append((score, evidence))

        source_evidence.sort(key=lambda item: item[0], reverse=True)
        test_evidence.sort(key=lambda item: item[0], reverse=True)

        return {
            "source_evidence": [
                item[1] for item in source_evidence[:limit]
            ],
            "test_evidence": [
                item[1] for item in test_evidence[:limit]
            ],
            "matched_terms": sorted(terms),
        }


def create_repository_context_analyzer():
    project_root = Path(__file__).resolve().parents[3]

    repository_path = (
        project_root
        / "generated_tasks"
        / "repositories"
        / "click"
    )

    return RepositoryContextAnalyzer(str(repository_path))
