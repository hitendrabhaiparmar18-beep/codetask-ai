
from fastapi import APIRouter, HTTPException

from app.services.duplicate_detector import (
    create_duplicate_detector,
)

from app.services.task_generation_service import (
    generate_feature_tasks,
)

from app.services.task_generator import (
    create_task_generator,
)

from app.services.task_validator import (
    create_task_validator,
)

from app.services.feature_novelty_checker import (
    create_feature_novelty_checker,
)

from app.services.semantic_review_service import (
    create_semantic_review_service,
)

from app.services.repository_context_analyzer import (
    create_repository_context_analyzer,
)

from app.services.deep_task_validator import (
    create_deep_task_validator,
)

from app.services.task_package_generator import (
    create_task_package_generator,
)

from app.services.task_validation_pipeline import (
    create_task_validation_pipeline,
)


router = APIRouter(
    prefix="/tasks",
    tags=["Tasks"],
)


@router.get("/inspect")
def inspect_repository():
    try:
        generator = create_task_generator()
        result = generator.inspect_repository()

        return {
            "success": True,
            "message": "Repository inspection completed",
            "data": result,
        }

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.post("/generate")
def generate_tasks():
    try:
        return generate_feature_tasks()

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.post("/generate-and-validate")
def generate_and_validate_tasks():
    try:
        generated = generate_feature_tasks()
        validator = create_task_validator()

        validation_reports = [
            validator.validate_task(task)
            for task in generated["tasks"]
        ]

        return {
            "success": True,
            "repository": "Click",
            "total_tasks": len(generated["tasks"]),
            "validated_tasks": validation_reports,
            "message": (
                "Initial source-code checks completed. "
                "Manual review is still required."
            ),
        }

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.post("/detect-duplicates")
def detect_duplicates():
    try:
        generated = generate_feature_tasks()
        detector = create_duplicate_detector()

        result = detector.detect_duplicates(
            generated["tasks"]
        )

        return {
            "success": True,
            "repository": "Click",
            "duplicate_analysis": result,
            "message": (
                "Duplicate detection completed. "
                "Manual review is required."
            ),
        }

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.post("/check-novelty")
def check_feature_novelty():
    try:
        generated = generate_feature_tasks()
        checker = create_feature_novelty_checker()

        novelty_reports = [
            checker.check_novelty(task)
            for task in generated["tasks"]
        ]

        return {
            "success": True,
            "repository": "Click",
            "total_tasks": len(generated["tasks"]),
            "novelty_reports": novelty_reports,
            "message": (
                "Feature novelty analysis completed. "
                "Manual review is required."
            ),
        }

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.post("/semantic-review")
def semantic_review_tasks():
    try:
        generated = generate_feature_tasks()

        novelty_checker = create_feature_novelty_checker()
        semantic_service = create_semantic_review_service()

        reports = []

        for task in generated["tasks"]:

            novelty = novelty_checker.check_novelty(task)

            semantic = semantic_service.review_task(
                task,
                novelty["source_matches"],
            )

            reports.append({
                "task_id": task.get("id"),
                "title": task.get("title"),
                "novelty_analysis": novelty,
                "semantic_review": semantic,
                "manual_review_required": True,
            })

        return {
            "success": True,
            "repository": "Click",
            "total_tasks": len(reports),
            "semantic_reports": reports,
            "message": (
                "AI semantic review completed. "
                "Human review is still required."
            ),
        }

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.get("/repository-context")
def get_repository_context():
    try:
        analyzer = create_repository_context_analyzer()
        context = analyzer.analyze_repository()

        return {
            "success": True,
            "message": "Repository context analyzed successfully.",
            "context": context,
        }

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.post("/deep-validate")
def deep_validate_tasks():
    try:
        generated = generate_feature_tasks()
        validator = create_deep_task_validator()

        result = validator.validate_tasks(
            generated["tasks"]
        )

        return {
            "success": True,
            "repository": "Click",
            "validation_type": "Deep Source and Test Evidence Analysis",
            "validation_result": result,
            "message": (
                "Deep task validation completed. "
                "Results are heuristic and require manual review."
            ),
        }

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.post("/packages/generate")
def generate_task_packages():
    try:
        generated = generate_feature_tasks()
        package_generator = create_task_package_generator()

        result = package_generator.generate_packages(
            generated["tasks"]
        )

        return {
            "success": True,
            "message": "Five task package scaffolds created.",
            "generated_tasks": generated["tasks"],
            "package_result": result,
        }

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.post("/validate-generated")
def validate_generated_tasks():
    try:
        pipeline = create_task_validation_pipeline()
        return pipeline.run_pipeline()

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))
