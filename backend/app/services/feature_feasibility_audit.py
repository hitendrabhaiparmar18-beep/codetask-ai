from pathlib import Path
import re

ROOT = (
    Path(__file__).resolve().parents[3]
    / "generated_tasks" / "repositories" / "click"
)

TASKS = {
    "PowerShell shell completion": [
        "powershell", "shell_completion", "BashComplete",
        "FishComplete", "ZshComplete"
    ],
    "Command deprecation warnings": [
        "deprecated", "deprecation", "warning"
    ],
    "Environment variable defaults for arguments": [
        "envvar", "Argument", "value_from_envvar"
    ],
    "Context-aware default values": [
        "default", "callable", "Context", "get_default"
    ],
    "Command name typo suggestions": [
        "NoSuchCommand", "get_close_matches",
        "suggestion", "unknown command"
    ],
}

def audit():
    if not ROOT.exists():
        raise FileNotFoundError(f"Click repository not found: {ROOT}")

    files = list((ROOT / "src" / "click").rglob("*.py"))
    files += list((ROOT / "tests").rglob("*.py"))

    print("CLICK REPOSITORY:", ROOT)
    print("FILES SCANNED:", len(files))

    for task, keywords in TASKS.items():
        matches = []

        for file in files:
            try:
                lines = file.read_text(
                    encoding="utf-8", errors="ignore"
                ).splitlines()
            except OSError:
                continue

            for number, line in enumerate(lines, 1):
                for keyword in keywords:
                    if re.search(re.escape(keyword), line, re.I):
                        matches.append(
                            (str(file.relative_to(ROOT)), number, line.strip())
                        )
                        break

        print("\n" + "=" * 65)
        print("TASK:", task)
        print("MATCHES:", len(matches))

        for path, number, line in matches[:8]:
            print(f"{path}:{number}: {line[:180]}")

        if not matches:
            print("No keyword matches found.")

if __name__ == "__main__":
    audit()
