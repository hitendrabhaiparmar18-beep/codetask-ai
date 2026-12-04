
import re
from difflib import SequenceMatcher
from itertools import combinations


class DuplicateDetector:

    def __init__(self, similarity_threshold: float = 0.72):
        self.similarity_threshold = similarity_threshold

    def normalize_text(self, text: str) -> str:
        """Normalize text before comparison."""

        text = str(text).lower()
        text = re.sub(r"[^a-z0-9_]+", " ", text)
        text = re.sub(r"\s+", " ", text)

        return text.strip()

    def extract_task_text(self, task: dict) -> dict:
        """Extract all important task fields."""

        requirements = task.get("requirements", [])

        if not isinstance(requirements, list):
            requirements = []

        return {
            "title": self.normalize_text(
                task.get("title", "")
            ),
            "description": self.normalize_text(
                task.get("description", "")
            ),
            "requirements": self.normalize_text(
                " ".join(str(item) for item in requirements)
            ),
            "expected_behavior": self.normalize_text(
                task.get("expected_behavior", "")
            ),
        }

    def calculate_similarity(
        self,
        text1: str,
        text2: str,
    ) -> float:

        first = self.normalize_text(text1)
        second = self.normalize_text(text2)

        if not first or not second:
            return 0.0

        return SequenceMatcher(
            None,
            first,
            second,
        ).ratio()

    def calculate_token_similarity(
        self,
        text1: str,
        text2: str,
    ) -> float:
        """Calculate word-level Jaccard similarity."""

        words1 = set(text1.split())
        words2 = set(text2.split())

        if not words1 or not words2:
            return 0.0

        intersection = words1.intersection(words2)
        union = words1.union(words2)

        return len(intersection) / len(union)

    def compare_tasks(
        self,
        task1: dict,
        task2: dict,
    ) -> dict:

        first = self.extract_task_text(task1)
        second = self.extract_task_text(task2)

        weights = {
            "title": 0.35,
            "description": 0.25,
            "requirements": 0.25,
            "expected_behavior": 0.15,
        }

        field_scores = {}

        for field, weight in weights.items():

            sequence_score = self.calculate_similarity(
                first[field],
                second[field],
            )

            token_score = self.calculate_token_similarity(
                first[field],
                second[field],
            )

            combined_score = (
                sequence_score * 0.50
                + token_score * 0.50
            )

            field_scores[field] = round(
                combined_score,
                3,
            )

        overall_score = sum(
            field_scores[field] * weights[field]
            for field in weights
        )

        return {
            "similarity": round(overall_score, 3),
            "field_scores": field_scores,
        }

    def detect_duplicates(self, tasks: list):
        """Compare every generated task pair."""

        duplicate_pairs = []
        duplicate_ids = set()

        for task1, task2 in combinations(tasks, 2):

            comparison = self.compare_tasks(
                task1,
                task2,
            )

            similarity = comparison["similarity"]

            if similarity >= self.similarity_threshold:

                duplicate_ids.add(task1.get("id"))
                duplicate_ids.add(task2.get("id"))

                duplicate_pairs.append({
                    "task_1_id": task1.get("id"),
                    "task_2_id": task2.get("id"),
                    "similarity": similarity,
                    "field_scores": comparison["field_scores"],
                    "status": "POSSIBLE_DUPLICATE",
                    "manual_review_required": True,
                })

        return {
            "total_tasks": len(tasks),
            "total_comparisons": len(tasks) * (len(tasks) - 1) // 2,
            "duplicate_count": len(duplicate_pairs),
            "duplicate_task_ids": sorted(
                duplicate_ids,
                key=lambda value: str(value),
            ),
            "duplicate_pairs": duplicate_pairs,
            "similarity_threshold": self.similarity_threshold,
            "manual_review_required": True,
            "note": (
                "Similarity is a lexical heuristic. "
                "It cannot independently prove semantic duplication."
            ),
        }


def create_duplicate_detector():
    return DuplicateDetector()
