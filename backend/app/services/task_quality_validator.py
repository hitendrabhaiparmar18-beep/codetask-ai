
import re
from pathlib import PurePosixPath


class TaskQualityValidator:
    BLOCKED_PLATFORM_PATTERNS = [
        r"\bsignal\.alarm\b",
        r"\bfork\s*\(",
        r"\bUnix[- ]only\b",
        r"\bLinux[- ]only\b",
    ]

    REQUIRED_FIELDS = [
        "title",
        "description",
        "requirements",
        "expected_behavior",
        "relevant_source_files",
        "novelty_rationale",
        "overlap_risks",
        "test_scenarios",
    ]

    def validate(self, task, repository_context=None):
        errors = []
        warnings = []

        if not isinstance(task, dict):
            return {
                "valid": False,
                "errors": ["Task must be a dictionary."],
                "warnings": [],
            }

        for field in self.REQUIRED_FIELDS:
            if field not in task:
                errors.append(f"Missing required field: {field}")

        if errors:
            return {
                "valid": False,
                "errors": errors,
                "warnings": warnings,
            }

        for field in [
            "title",
            "description",
            "expected_behavior",
            "novelty_rationale",
            "overlap_risks",
        ]:
            if not isinstance(task[field], str) or not task[field].strip():
                errors.append(f"Invalid or empty field: {field}")

        for field in ["requirements", "test_scenarios",
                      "relevant_source_files"]:
            if not isinstance(task[field], list):
                errors.append(f"{field} must be a list.")

        if errors:
            return {
                "valid": False,
                "errors": errors,
                "warnings": warnings,
            }

        if len(task["requirements"]) < 3:
            errors.append("At least 3 requirements are needed.")

        if len(task["test_scenarios"]) < 3:
            errors.append("At least 3 test scenarios are needed.")

        if not task["relevant_source_files"]:
            errors.append("At least one relevant source file is required.")

        task_text = " ".join([
            task["title"],
            task["description"],
            task["expected_behavior"],
            " ".join(task["requirements"]),
        ]).casefold()

        for pattern in self.BLOCKED_PLATFORM_PATTERNS:
            if re.search(pattern, task_text):
                errors.append(
                    f"Potential platform compatibility issue: {pattern}"
                )

        if repository_context:
            known_files = {
                item["file"].replace("\\", "/")
                for item in repository_context.get("source_files", [])
            }

            for file_path in task["relevant_source_files"]:
                normalized = str(PurePosixPath(file_path))

                if normalized not in known_files:
                    warnings.append(
                        f"Source file not found in analyzed context: {file_path}"
                    )

        if len(set(task["test_scenarios"])) != len(task["test_scenarios"]):
            errors.append("Duplicate test scenarios found.")

        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
        }
