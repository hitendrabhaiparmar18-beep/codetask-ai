# CodeTask AI – Technical Explanation

## 1. Objective
CodeTask AI is a prototype Coding Task Factory. It analyzes a software repository and generates structured coding tasks for engineering work.

## 2. Architecture
- React + Vite frontend
- FastAPI backend
- Repository analysis services
- AI-assisted task generation
- Quality and duplicate validation pipeline
- Task package generation
- Harbor-based Oracle and NOP evaluation evidence

## 3. Task generation flow
1. User supplies a repository identifier.
2. Backend retrieves and analyzes repository context.
3. Source files and tests are analyzed.
4. The generator creates candidate coding tasks.
5. Quality validation checks task completeness.
6. Lexical duplicate analysis compares task pairs.
7. Semantic review evaluates whether tasks are functionally distinct.
8. The API returns structured tasks and review status.

## 4. Demonstrated API run
A live request for pallets/click returned five tasks.
The observed run analyzed eight source files and 59 test files.
It reported quality_validation=passed and zero duplicate pairs.
The run also returned generation_status=REVIEW_REQUIRED.
Semantic review marked manual review as required; therefore automatic approval is not claimed.

## 5. Coding task packages
Four task packages are included:
- Task 2: Dictionary option type for key-value pairs
- Task 3: Built-in regex option type
- Task 4: Human-readable size option type
- Task 5: Human-readable duration option type

Task 1 was excluded because it duplicated existing Click functionality.

## 6. Validation
Harbor Oracle and NOP results are included where available.
Task 5 recorded:
- Oracle reward: 1.0
- NOP reward: 0.0
- Completed trials: 1 each
- Trial errors: 0

Task-specific tests and regression tests are included in their task packages.

## 7. Human oversight
Semantic similarity tools assist reviewers but do not replace engineering judgement.
A REVIEW_REQUIRED result means human review is needed before approving generated tasks.

## 8. Limitations
This is a prototype. Generated tasks require repository-specific engineering review before implementation.
