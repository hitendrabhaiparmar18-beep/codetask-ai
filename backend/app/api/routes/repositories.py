
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services.repository_manager import clone_repository

router = APIRouter(
    prefix="/repositories",
    tags=["Repositories"],
)


class CloneRequest(BaseModel):
    repository_name: str
    baseline_commit: str


@router.get("/")
async def get_supported_repositories():
    return {
        "success": True,
        "repositories": [
            {
                "name": "Click",
                "url": "https://github.com/pallets/click",
                "language": "Python",
            },
            {
                "name": "Zod",
                "url": "https://github.com/colinhacks/zod",
                "language": "TypeScript",
            },
            {
                "name": "JsonCpp",
                "url": "https://github.com/open-source-parsers/jsoncpp",
                "language": "C++",
            },
        ],
    }


@router.post("/clone")
def clone_repository_api(request: CloneRequest):
    try:
        result = clone_repository(
            repository_name=request.repository_name,
            baseline_commit=request.baseline_commit,
        )

        return result

    except (ValueError, FileExistsError) as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Repository cloning failed: {error}",
        )
