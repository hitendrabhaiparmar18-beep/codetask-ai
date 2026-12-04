from pathlib import Path


class TaskGenerator:
    def __init__(self, repository_path: str):
        self.repository_path = Path(repository_path)

        if not self.repository_path.exists():
            raise FileNotFoundError(
                f"Repository not found: {self.repository_path}"
            )

    def inspect_repository(self):
        """Collect basic information about the Click repository."""

        python_files = list(
            self.repository_path.rglob("*.py")
        )

        test_files = [
            file for file in python_files
            if "test" in file.name.lower()
            or "tests" in file.parts
        ]

        return {
            "repository": "Click",
            "total_python_files": len(python_files),
            "total_test_files": len(test_files),
            "python_file_samples": [
                str(file.relative_to(self.repository_path))
                for file in python_files[:20]
            ],
            "test_file_samples": [
                str(file.relative_to(self.repository_path))
                for file in test_files[:20]
            ],
        }


def create_task_generator():
    project_root = Path(__file__).resolve().parents[3]

    repository_path = (
        project_root / "generated_tasks" / "repositories" / "click"
    )

    return TaskGenerator(str(repository_path))