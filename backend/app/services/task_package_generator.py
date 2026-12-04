
import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path


REPOSITORY_NAME = "Click"
REPOSITORY_URL = "https://github.com/pallets/click"
BASE_COMMIT = "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
REPOSITORY_VERSION = "8.5.1"
REPOSITORY_LICENSE = "BSD-3-Clause"


class TaskPackageGenerator:

    def __init__(self):
        self.project_root = Path(__file__).resolve().parents[3]

        self.repository_path = (
            self.project_root
            / "generated_tasks"
            / "repositories"
            / "click"
        )

        self.output_root = (
            self.project_root
            / "generated_tasks"
            / "task_packages"
        )

    def verify_repository(self):
        if not self.repository_path.exists():
            raise FileNotFoundError(
                f"Click repository not found: {self.repository_path}"
            )

        result = subprocess.run(
            [
                "git",
                "-C",
                str(self.repository_path),
                "rev-parse",
                "HEAD",
            ],
            capture_output=True,
            text=True,
            check=True,
        )

        actual_commit = result.stdout.strip()

        if actual_commit != BASE_COMMIT:
            raise ValueError(
                "Repository base commit mismatch. "
                f"Expected: {BASE_COMMIT}, "
                f"Found: {actual_commit}"
            )

        return actual_commit

    @staticmethod
    def toml_string(value):
        return json.dumps(str(value), ensure_ascii=False)

    @staticmethod
    def slugify(value):
        slug = re.sub(
            r"[^a-z0-9]+",
            "-",
            str(value).lower(),
        ).strip("-")

        return slug or "feature-task"

    def create_instruction(self, task):

        requirements = task.get("requirements", [])

        if not isinstance(requirements, list):
            requirements = []

        requirement_text = "\n".join(
            f"{index}. {item}"
            for index, item in enumerate(
                requirements,
                start=1,
            )
        )

        return f"""# {task.get("title", "Feature Development Task")}

## Repository

- Repository: {REPOSITORY_NAME}
- Version: {REPOSITORY_VERSION}
- Base commit: `{BASE_COMMIT}`
- License: {REPOSITORY_LICENSE}

## Task Description

{task.get("description", "")}

## Requirements

{requirement_text}

## Expected Behavior

{task.get("expected_behavior", "")}

## Implementation Instructions

1. Inspect the existing repository before making changes.
2. Implement the requested new feature.
3. Preserve existing behavior and backward compatibility.
4. Add automated tests for the new feature.
5. Ensure existing regression tests continue to pass.
6. Do not modify unrelated functionality.
7. Do not introduce malicious code, credentials, or external network dependencies.

## Validation

Run the repository's existing pytest suite and the new feature tests.

The implementation must satisfy all requirements above.
"""

    def create_task_toml(self, task, package_number):

        task_slug = self.slugify(
            task.get("title", f"click-task-{package_number}")
        )

        task_name = f"codetask-ai/{task_slug}"

        return f"""[task]
name = {self.toml_string(task_name)}
description = {self.toml_string(task.get("description", ""))}

[environment]
build_timeout_sec = 600
cpus = 2
memory_mb = 4096

[agent]
timeout_sec = 900

[verifier]
timeout_sec = 180
environment_mode = "shared"

[metadata]
difficulty = "medium"
category = "software_engineering"
repository_name = {self.toml_string(REPOSITORY_NAME)}
repository_url = {self.toml_string(REPOSITORY_URL)}
repository_version = {self.toml_string(REPOSITORY_VERSION)}
base_commit = {self.toml_string(BASE_COMMIT)}
repository_license = {self.toml_string(REPOSITORY_LICENSE)}
task_id = {self.toml_string(task.get("id", f"click-task-{package_number}"))}
"""

    def create_dockerfile(self):

        return f"""FROM python:3.12-slim

WORKDIR /workspace

RUN apt-get update && apt-get install -y --no-install-recommends \\
    git \\
    && rm -rf /var/lib/apt/lists/*

RUN git init . \\
    && git remote add origin {REPOSITORY_URL}.git \\
    && git fetch --depth 1 origin {BASE_COMMIT} \\
    && git checkout FETCH_HEAD

RUN pip install --no-cache-dir -e . "pytest==8.4.2"

WORKDIR /workspace
"""

    def create_package(self, task, package_number, run_directory):

        task_slug = self.slugify(
            task.get("title", f"feature-task-{package_number}")
        )

        package_path = (
            run_directory
            / f"task_{package_number}_{task_slug}"
        )

        solution_path = package_path / "solution"
        tests_path = package_path / "tests"
        environment_path = package_path / "environment"

        solution_path.mkdir(parents=True, exist_ok=True)
        tests_path.mkdir(parents=True, exist_ok=True)
        environment_path.mkdir(parents=True, exist_ok=True)

        (package_path / "instruction.md").write_text(
            self.create_instruction(task),
            encoding="utf-8",
        )

        (solution_path / "README.md").write_text(
            "# Reference Solution\n\n"
            "Reference implementation patch is pending.\n"
            "Generate and verify the actual feature patch "
            "before Oracle validation.\n",
            encoding="utf-8",
        )

        (tests_path / "README.md").write_text(
            "# Feature Tests\n\n"
            "Add verified automated tests for the requested feature.\n"
            "Do not run Harbor validation until feature tests "
            "and regression tests are ready.\n",
            encoding="utf-8",
        )

        (tests_path / "fail_to_pass.json").write_text(
            json.dumps([], indent=2),
            encoding="utf-8",
        )

        (tests_path / "pass_to_pass.json").write_text(
            json.dumps([], indent=2),
            encoding="utf-8",
        )

        (environment_path / "Dockerfile").write_text(
            self.create_dockerfile(),
            encoding="utf-8",
        )

        (package_path / "task.toml").write_text(
            self.create_task_toml(task, package_number),
            encoding="utf-8",
        )

        return {
            "task_id": task.get("id"),
            "title": task.get("title"),
            "package_path": str(package_path),
            "status": "SCAFFOLD_CREATED",
        }

    def generate_packages(self, tasks):

        if not isinstance(tasks, list) or len(tasks) != 5:
            raise ValueError(
                "Exactly 5 generated tasks are required."
            )

        for index, task in enumerate(tasks, start=1):
            if not isinstance(task, dict):
                raise ValueError(
                    f"Task {index} must be a dictionary."
                )

            if not task.get("title") or not task.get("description"):
                raise ValueError(
                    f"Task {index} is missing its title or description."
                )

        actual_commit = self.verify_repository()

        self.output_root.mkdir(
            parents=True,
            exist_ok=True,
        )

        timestamp = datetime.now(
            timezone.utc
        ).strftime("%Y%m%d_%H%M%S")

        run_directory = (
            self.output_root / f"run_{timestamp}"
        )

        run_directory.mkdir(
            parents=True,
            exist_ok=False,
        )

        packages = []

        for index, task in enumerate(tasks, start=1):

            package = self.create_package(
                task,
                index,
                run_directory,
            )

            packages.append(package)

        return {
            "success": True,
            "repository": REPOSITORY_NAME,
            "base_commit": actual_commit,
            "total_packages": len(packages),
            "package_status": "SCAFFOLD_CREATED",
            "packages": packages,
            "next_step": (
                "Generate and verify reference solution patches "
                "and feature tests before Harbor validation."
            ),
        }


def create_task_package_generator():
    return TaskPackageGenerator()
