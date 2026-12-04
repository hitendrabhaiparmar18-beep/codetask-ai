
import ast
import json
import re
from pathlib import Path

from app.services.openai_service import get_openai_service


class SemanticReviewService:

    def __init__(self, repository_path: str):
        self.repository_path = Path(repository_path).resolve()

        if not self.repository_path.exists():
            raise FileNotFoundError(
                f"Repository not found: {self.repository_path}"
            )

        self.ai_service = get_openai_service()

    def extract_source_evidence(self, source_matches: list):
        evidence = []

        for match in source_matches[:2]:
            relative_path = match.get("file", "")
            file_path = (
                self.repository_path / relative_path
            ).resolve()

            if not file_path.is_relative_to(self.repository_path):
                continue

            if not file_path.is_file():
                continue

            try:
                content = file_path.read_text(
                    encoding="utf-8",
                    errors="ignore",
                )

                try:
                    tree = ast.parse(content)
                except SyntaxError:
                    continue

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
                        symbols.append(node.name)

                evidence.append({
                    "file": relative_path,
                    "matched_terms": match.get("matched_terms", []),
                    "matched_symbols": match.get("matched_symbols", []),
                    "source_excerpt": content[:500],
                    "python_symbols": symbols[:10],
                })

            except OSError:
                continue

        return evidence

    def review_task(self, task: dict, source_matches: list):
        title = str(task.get("title", ""))
        description = str(task.get("description", ""))

        source_evidence = self.extract_source_evidence(
            source_matches
        )

        if not source_evidence:
            return {
                "verdict": "INSUFFICIENT_EVIDENCE",
                "confidence": 0.0,
                "reason": "No readable source-code evidence found.",
                "evidence_files": [],
                "missing_evidence": [
                    "Relevant source implementation"
                ],
                "manual_review_required": True,
            }

        prompt = f"""
You are reviewing a proposed feature for the Click repository.

PROPOSED FEATURE:
Title: {title}
Description: {description}

ACTUAL SOURCE CODE EVIDENCE:
{json.dumps(source_evidence, separators=(",", ":"))}

Rules:
1. Check whether existing code already provides the behavior.
2. Distinguish partial support from complete support.
3. Do not treat documentation as proof of implementation.
4. Do not invent functions or behavior.
5. Do not claim the entire repository was reviewed.
6. Never automatically approve a task.

Return one valid JSON object:
{{
  "verdict": "INSUFFICIENT_EVIDENCE",
  "confidence": 0.0,
  "reason": "Explanation",
  "evidence_files": [],
  "missing_evidence": [],
  "manual_review_required": true
}}

Allowed verdicts:
POSSIBLY_EXISTING
POSSIBLY_NEW
INSUFFICIENT_EVIDENCE
"""

        response = self.ai_service.generate_text(
            prompt,
            max_tokens=1000,
        )

        return self._parse_response(response)

    def review_task_pairs(self, tasks):
        """
        Compare all task pairs in one AI request.
        This is a semantic review, not proof of originality.
        """

        if not isinstance(tasks, list) or len(tasks) < 2:
            return {
                "total_comparisons": 0,
                "comparisons": [],
                "manual_review_required": True,
            }

        pairs = []

        for i in range(len(tasks)):
            for j in range(i + 1, len(tasks)):
                task_a = tasks[i]
                task_b = tasks[j]

                pairs.append({
                    "pair_id": f"{i + 1}-{j + 1}",
                    "task_a": {
                        "title": task_a.get("title", ""),
                        "description": task_a.get("description", ""),
                        "requirements": task_a.get("requirements", []),
                        "expected_behavior": task_a.get(
                            "expected_behavior", ""
                        ),
                        "test_scenarios": task_a.get(
                            "test_scenarios", []
                        ),
                    },
                    "task_b": {
                        "title": task_b.get("title", ""),
                        "description": task_b.get("description", ""),
                        "requirements": task_b.get("requirements", []),
                        "expected_behavior": task_b.get(
                            "expected_behavior", ""
                        ),
                        "test_scenarios": task_b.get(
                            "test_scenarios", []
                        ),
                    },
                })

        prompt = f"""
You are a senior software architect reviewing feature-task diversity.

Compare each pair of proposed Click repository tasks.

TASK PAIRS:
{json.dumps(pairs, separators=(",", ":"))}

For each pair, compare:
1. Core user problem.
2. Intended feature and purpose.
3. Expected behavior.
4. Requirements and implementation outcome.
5. User interaction and test scenarios.

Important rules:
- Different wording does not mean different features.
- Different implementation approaches to the same user problem
  may still be duplicates.
- Tasks are distinct only when their core behavior and user problem
  are substantively different.
- Be conservative.
- Do not claim repository-level novelty.
- Do not automatically approve any task.
- If uncertain, choose NEEDS_MANUAL_REVIEW.

Return ONLY valid JSON in this structure:
{{
  "comparisons": [
    {{
      "pair_id": "1-2",
      "verdict": "POSSIBLE_DUPLICATE",
      "confidence": 0.90,
      "reason": "Explanation",
      "manual_review_required": true
    }}
  ]
}}

Allowed verdicts:
POSSIBLE_DUPLICATE
DISTINCT
NEEDS_MANUAL_REVIEW

Include every supplied pair exactly once.
"""

        try:
            response = self.ai_service.generate_text(
                prompt,
                max_tokens=1800,
            )

            result = self._parse_pair_response(
                response,
                pairs,
            )

            return {
                "total_comparisons": len(pairs),
                "comparisons": result,
                "manual_review_required": True,
            }

        except Exception as error:
            return {
                "total_comparisons": len(pairs),
                "comparisons": [
                    {
                        "pair_id": pair["pair_id"],
                        "verdict": "NEEDS_MANUAL_REVIEW",
                        "confidence": 0.0,
                        "reason": str(error),
                        "manual_review_required": True,
                    }
                    for pair in pairs
                ],
                "manual_review_required": True,
            }

    def _parse_pair_response(self, response, expected_pairs):
        data = json.loads(self._clean_json(response))

        if not isinstance(data, dict):
            raise ValueError("AI pair response must be an object.")

        comparisons = data.get("comparisons")

        if not isinstance(comparisons, list):
            raise ValueError("Missing comparisons list.")

        expected_ids = {
            pair["pair_id"] for pair in expected_pairs
        }

        received = {}

        allowed_verdicts = {
            "POSSIBLE_DUPLICATE",
            "DISTINCT",
            "NEEDS_MANUAL_REVIEW",
        }

        for item in comparisons:
            pair_id = item.get("pair_id")

            if pair_id not in expected_ids or pair_id in received:
                raise ValueError("Invalid or duplicate pair ID.")

            if item.get("verdict") not in allowed_verdicts:
                raise ValueError("Invalid pair verdict.")

            confidence = float(item.get("confidence", 0.0))

            if not 0.0 <= confidence <= 1.0:
                raise ValueError("Invalid confidence value.")

            received[pair_id] = {
                "pair_id": pair_id,
                "verdict": item["verdict"],
                "confidence": confidence,
                "reason": str(item.get("reason", "")),
                "manual_review_required": True,
            }

        if set(received) != expected_ids:
            raise ValueError("AI did not review every task pair.")

        return [
            received[pair["pair_id"]]
            for pair in expected_pairs
        ]

    def _clean_json(self, response):
        cleaned = response.strip()

        cleaned = re.sub(
            r"^```(?:json)?\s*|\s*```$",
            "",
            cleaned,
            flags=re.IGNORECASE,
        )

        return cleaned

    def _parse_response(self, response):
        try:
            result = json.loads(self._clean_json(response))

            allowed_verdicts = {
                "POSSIBLY_EXISTING",
                "POSSIBLY_NEW",
                "INSUFFICIENT_EVIDENCE",
            }

            if result.get("verdict") not in allowed_verdicts:
                raise ValueError("Invalid AI verdict")

            confidence = float(result.get("confidence", 0.0))

            if not 0 <= confidence <= 1:
                raise ValueError("Invalid confidence")

            result["manual_review_required"] = True
            return result

        except (ValueError, TypeError, json.JSONDecodeError):
            return {
                "verdict": "INSUFFICIENT_EVIDENCE",
                "confidence": 0.0,
                "reason": "AI response could not be validated.",
                "evidence_files": [],
                "missing_evidence": [
                    "Valid structured AI review"
                ],
                "manual_review_required": True,
            }


def create_semantic_review_service():

    project_root = Path(__file__).resolve().parents[3]

    repository_path = (
        project_root
        / "generated_tasks"
        / "repositories"
        / "click"
    )

    return SemanticReviewService(str(repository_path))
