
from app.services.task_generation_service import (
    generate_feature_tasks,
)

from app.services.duplicate_detector import (
    create_duplicate_detector,
)

from app.services.feature_novelty_checker import (
    create_feature_novelty_checker,
)


class TaskValidationPipeline:

    def run_pipeline(self):

        # Generate exactly one task set.
        generated = generate_feature_tasks()
        tasks = generated.get("tasks", [])

        if len(tasks) != 5:
            raise ValueError(
                "Pipeline requires exactly 5 generated tasks."
            )

        # Check duplicates within the same task set.
        duplicate_detector = create_duplicate_detector()
        duplicate_result = duplicate_detector.detect_duplicates(
            tasks
        )

        # Check repository source-code evidence.
        novelty_checker = create_feature_novelty_checker()

        novelty_reports = [
            novelty_checker.check_novelty(task)
            for task in tasks
        ]

        duplicate_ids = set(
            duplicate_result["duplicate_task_ids"]
        )

        reports = []

        for task in tasks:

            task_id = task.get("id")

            novelty_report = next(
                (
                    report
                    for report in novelty_reports
                    if report["task_id"] == task_id
                ),
                None,
            )

            is_duplicate = task_id in duplicate_ids

            if is_duplicate:
                status = "POSSIBLE_DUPLICATE"

            elif novelty_report["status"] == "REVIEW_REQUIRED":
                status = "REVIEW_REQUIRED"

            else:
                status = "POSSIBLY_NEW"

            reports.append({
                "task_id": task_id,
                "title": task.get("title"),
                "duplicate_status": (
                    "POSSIBLE_DUPLICATE"
                    if is_duplicate
                    else "NO_LEXICAL_DUPLICATE_FOUND"
                ),
                "novelty_status": novelty_report["status"],
                "final_status": status,
                "novelty_evidence": novelty_report[
                    "source_matches"
                ],
                "manual_review_required": True,
            })

        return {
            "success": True,
            "repository": generated.get("repository", "Click"),
            "total_tasks": len(tasks),
            "duplicate_analysis": duplicate_result,
            "novelty_analysis": {
                "total_tasks": len(novelty_reports),
                "reports": novelty_reports,
            },
            "validation_summary": {
                "possible_duplicates": sum(
                    item["final_status"] == "POSSIBLE_DUPLICATE"
                    for item in reports
                ),
                "review_required": sum(
                    item["final_status"] == "REVIEW_REQUIRED"
                    for item in reports
                ),
                "possibly_new": sum(
                    item["final_status"] == "POSSIBLY_NEW"
                    for item in reports
                ),
                "automatic_approval": False,
                "manual_review_required": True,
            },
            "task_reports": reports,
            "generated_tasks": tasks,
            "message": (
                "Five tasks generated and checked using the same "
                "task set. Results are heuristic and require "
                "manual review before package approval."
            ),
        }


def create_task_validation_pipeline():
    return TaskValidationPipeline()
