from difflib import SequenceMatcher
import re


class SemanticDuplicateChecker:

    def normalize(self, text):
        text = str(text).casefold()
        text = re.sub(r"[^a-z0-9\s]", " ", text)
        return " ".join(text.split())

    def task_text(self, task):
        parts = [
            task.get("title", ""),
            task.get("description", ""),
            task.get("expected_behavior", ""),
            " ".join(task.get("requirements", [])),
            " ".join(task.get("test_scenarios", [])),
        ]
        return self.normalize(" ".join(parts))

    def compare(self, task_a, task_b):
        text_a = self.task_text(task_a)
        text_b = self.task_text(task_b)

        similarity = SequenceMatcher(
            None, text_a, text_b
        ).ratio()

        return {
            "task_a": task_a.get("title", ""),
            "task_b": task_b.get("title", ""),
            "similarity": round(similarity, 3),
            "review_required": similarity >= 0.45,
        }

    def check_tasks(self, tasks):
        comparisons = []

        for i in range(len(tasks)):
            for j in range(i + 1, len(tasks)):
                comparisons.append(
                    self.compare(tasks[i], tasks[j])
                )

        return {
            "total_tasks": len(tasks),
            "total_comparisons": len(comparisons),
            "comparisons": comparisons,
            "review_required": any(
                item["review_required"]
                for item in comparisons
            ),
        }
