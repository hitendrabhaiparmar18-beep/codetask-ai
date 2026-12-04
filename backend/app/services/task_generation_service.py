
import json
import re

from app.services.openai_service import get_openai_service
from app.services.repository_context_analyzer import (
    create_repository_context_analyzer,
)
from app.services.task_quality_validator import TaskQualityValidator
from app.services.semantic_duplicate_checker import (
    SemanticDuplicateChecker,
)
from app.services.semantic_review_service import (
    create_semantic_review_service,
)


class TaskGenerationService:

    BLOCKED_PATTERNS = {
        "mutually exclusive options": [
            r"mutually exclusive",
            r"exclusive option groups?",
        ],
        "JSON parameter type": [
            r"json parameter type",
            r"click\.json",
        ],
        "async command support": [
            r"\basync commands?\b",
            r"\basync command execution\b",
            r"\basync callbacks?\b",
        ],
        "command tree JSON export": [
            r"command tree.*json",
            r"to_json",
        ],
        "JSON configuration loading": [
            r"json configuration loading",
            r"json config loading",
        ],
        "multiple aliases": [
            r"multiple command aliases",
            r"aliases per command",
        ],
        "option groups": [
            r"option groups?",
            r"grouped options",
            r"structured help",
        ],
        "Click Path": [
            r"click\.path",
            r"path parameter type",
        ],
        "command examples": [
            r"command examples?",
            r"examples decorator",
        ],
        "required subcommand": [
            r"require subcommand",
            r"mandatory subcommand",
        ],
        "prompt retry": [
            r"validated prompt with retry",
            r"prompt retry loop",
            r"prompt.*max_attempts",
        ],
    }

    REQUIRED_FIELDS = [
        "id",
        "title",
        "description",
        "requirements",
        "expected_behavior",
        "relevant_source_files",
        "novelty_rationale",
        "overlap_risks",
        "test_scenarios",
    ]

    def __init__(self):
        self.ai = get_openai_service()
        self.quality_validator = TaskQualityValidator()
        self.duplicate_checker = SemanticDuplicateChecker()
        self.semantic_reviewer = create_semantic_review_service()

    def check_blocked_features(self, task):
        text = " ".join([
            task.get("title", ""),
            task.get("description", ""),
            " ".join(task.get("requirements", [])),
            task.get("expected_behavior", ""),
        ]).casefold()

        blocked = []

        for feature, patterns in self.BLOCKED_PATTERNS.items():
            if any(re.search(pattern, text) for pattern in patterns):
                blocked.append(feature)

        return blocked

    def validate_task(self, task, task_id, repository_context):
        if not isinstance(task, dict):
            raise ValueError(
                f"Task {task_id} must be a JSON object."
            )

        missing = [
            field for field in self.REQUIRED_FIELDS
            if field not in task
        ]

        if missing:
            raise ValueError(
                f"Task {task_id} missing fields: {missing}"
            )

        for field in [
            "title",
            "description",
            "expected_behavior",
            "novelty_rationale",
            "overlap_risks",
        ]:
            if not isinstance(task[field], str) or not task[field].strip():
                raise ValueError(
                    f"Task {task_id}: invalid {field}"
                )

        for field in [
            "requirements",
            "test_scenarios",
            "relevant_source_files",
        ]:
            if not isinstance(task[field], list):
                raise ValueError(
                    f"Task {task_id}: {field} must be a list."
                )

        for field in ["requirements", "test_scenarios"]:
            if any(
                not isinstance(item, str) or not item.strip()
                for item in task[field]
            ):
                raise ValueError(
                    f"Task {task_id}: {field} contains invalid entries."
                )

        if len(task["requirements"]) < 3:
            raise ValueError(
                f"Task {task_id} needs at least 3 requirements."
            )

        if len(task["test_scenarios"]) < 3:
            raise ValueError(
                f"Task {task_id} needs at least 3 test scenarios."
            )

        if not task["relevant_source_files"]:
            raise ValueError(
                f"Task {task_id} needs relevant source files."
            )

        blocked = self.check_blocked_features(task)

        if blocked:
            raise ValueError(
                f"Task {task_id} contains prohibited features: {blocked}"
            )

        quality_result = self.quality_validator.validate(
            task,
            repository_context,
        )

        if not quality_result["valid"]:
            raise ValueError(
                f"Task {task_id} failed quality validation: "
                f"{quality_result['errors']}"
            )

        task["id"] = task_id
        task["quality_validation"] = {
            "status": "passed",
            "warnings": quality_result["warnings"],
        }

        return task


    def generate_one_task(
        self,
        task_id,
        repository_context,
        previous_titles,
    ):
        prompt = f"""
You are a senior Python software architect.

Repository: pallets/click
Version: 8.5.1
Base commit: cf19179e8e2fd54c601378cec9e0d21bb12b6fb1

REPOSITORY CONTEXT:
{json.dumps(repository_context, separators=(",", ":"))}

Generate EXACTLY ONE new feature-development task.

Task number: {task_id} of 5.

Previously generated task titles:
{json.dumps(previous_titles)}

Avoid these features:
- Mutually exclusive option groups
- JSON parameter type
- Async callbacks and async command support
- Command tree JSON export
- JSON configuration loading
- Multiple command aliases
- Structured option groups
- Generic Path parameter type
- Command Examples decorator
- Required subcommand enforcement
- Prompt retry and custom prompt validation

Do not propose existing Click functionality.
Do not create bug fixes, documentation-only tasks or refactoring.
Use actual source files from repository context.
Do not claim novelty is conclusively verified.

Return ONLY one valid JSON object in this format:
{{
  "task": {{
    "id": {task_id},
    "title": "Short feature title",
    "description": "Maximum 40 words",
    "requirements": [
      "Requirement 1",
      "Requirement 2",
      "Requirement 3"
    ],
    "expected_behavior": "Maximum 30 words",
    "relevant_source_files": ["src/click/core.py"],
    "novelty_rationale": "Maximum 25 words",
    "overlap_risks": "Maximum 20 words",
    "test_scenarios": ["Test 1", "Test 2", "Test 3"]
  }}
}}

Return compact JSON only. No Markdown.
"""

        last_error = None

        for attempt in range(1, 4):
            try:
                current_prompt = prompt

                if attempt > 1:
                    current_prompt += """
IMPORTANT: Your previous response was invalid.
Generate a COMPLETE, compact, valid JSON object.
Do not truncate the response.
Do not use Markdown code fences.
"""

                response = self.ai.generate_text(
                    current_prompt,
                    max_tokens=1800,
                )

                cleaned = response.strip()

                # Remove Markdown code fences if present.
                cleaned = re.sub(
                    r"^```(?:json)?\s*|\s*```$",
                    "",
                    cleaned,
                    flags=re.IGNORECASE,
                ).strip()

                data = json.loads(cleaned)

                if not isinstance(data, dict) or "task" not in data:
                    raise ValueError(
                        "AI response must contain a task object."
                    )

                return self.validate_task(
                    data["task"],
                    task_id,
                    repository_context,
                )

            except (json.JSONDecodeError, ValueError) as error:
                last_error = error

        raise ValueError(
            f"Task {task_id} failed after 3 attempts: {last_error}"
        )


    def generate_tasks(self):
        analyzer = create_repository_context_analyzer()
        repository_info = analyzer.analyze_repository()

        source_files = [
            {
                "file": item["file"],
                "classes": item["classes"][:3],
                "functions": item["functions"][:5],
            }
            for item in repository_info["source_files"]
            if item["file"].replace("\\", "/").startswith("src/click/")
        ][:8]

        context = {
            "repository": repository_info["repository"],
            "source_files": source_files,
        }

        tasks = []

        # Generate five tasks using five separate AI requests.
        for task_id in range(1, 6):
            previous_titles = [
                task["title"] for task in tasks
            ]

            try:
                task = self.generate_one_task(
                    task_id,
                    context,
                    previous_titles,
                )
                tasks.append(task)

            except Exception as error:
                raise ValueError(
                    f"Generation stopped at task {task_id}. "
                    f"Generated {len(tasks)} of 5 tasks. "
                    f"Error: {error}"
                ) from error

        titles = [
            task["title"].strip().casefold()
            for task in tasks
        ]

        if len(set(titles)) != 5:
            raise ValueError(
                "Generated tasks contain duplicate titles."
            )

        # Step 1: Lexical similarity comparison.
        lexical_result = self.duplicate_checker.check_tasks(tasks)

        # Step 2: AI semantic comparison of all ten pairs.
        semantic_result = self.semantic_reviewer.review_task_pairs(
            tasks
        )

        semantic_comparisons = semantic_result.get(
            "comparisons", []
        )

        duplicate_pairs = [
            item for item in semantic_comparisons
            if item.get("verdict") == "POSSIBLE_DUPLICATE"
        ]

        manual_review_pairs = [
            item for item in semantic_comparisons
            if item.get("verdict") == "NEEDS_MANUAL_REVIEW"
        ]

        # Candidate tasks are not automatically approved.
        return {
            "success": True,
            "repository": "Click",
            "repository_version": "8.5.1",
            "base_commit": (
                "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
            ),
            "total_tasks": len(tasks),
            "generation_strategy": "one_task_per_request",
            "repository_context": {
                "source_files_analyzed": len(source_files),
                "test_files_analyzed": (
                    repository_info["total_test_files"]
                ),
            },
            "quality_validation": "passed",
            "lexical_duplicate_analysis": lexical_result,
            "semantic_review": semantic_result,
            "duplicate_pair_count": len(duplicate_pairs),
            "manual_review_pair_count": len(manual_review_pairs),
            "generation_status": "REVIEW_REQUIRED",
            "automatic_approval": False,
            "tasks": tasks,
        }


def generate_feature_tasks():
    service = TaskGenerationService()
    return service.generate_tasks()
