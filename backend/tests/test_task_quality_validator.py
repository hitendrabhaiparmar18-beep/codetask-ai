from app.services.task_quality_validator import TaskQualityValidator


def sample_task():
    return {
        "id": 1,
        "title": "Command execution timeout",
        "description": "Add timeout support to commands.",
        "requirements": [
            "Add timeout parameter.",
            "Stop command after timeout.",
            "Raise Click.Abort."
        ],
        "expected_behavior": "Command aborts after timeout.",
        "relevant_source_files": ["src/click/core.py"],
        "novelty_rationale": "Adds timeout support.",
        "overlap_risks": "Signal handling conflicts.",
        "test_scenarios": [
            "Command finishes before timeout.",
            "Command exceeds timeout.",
            "Timeout raises Abort."
        ]
    }


def test_valid_task_passes():
    result = TaskQualityValidator().validate(sample_task())
    assert result["valid"] is True
    assert result["errors"] == []


def test_missing_field_fails():
    task = sample_task()
    del task["title"]
    result = TaskQualityValidator().validate(task)
    assert result["valid"] is False


def test_unix_signal_alarm_is_rejected():
    task = sample_task()
    task["requirements"].append(
        "Implement timeout using signal.alarm on Unix."
    )
    result = TaskQualityValidator().validate(task)
    assert result["valid"] is False


def test_insufficient_requirements_fail():
    task = sample_task()
    task["requirements"] = ["Only one requirement"]
    result = TaskQualityValidator().validate(task)
    assert result["valid"] is False
