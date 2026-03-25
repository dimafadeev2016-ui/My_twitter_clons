from fastapi import APIRouter
from sqlalchemy import select

from api.schemas import User
from core.config import API_KEY_DEFAULT
from core.models import db_helper

router = APIRouter(
    tags=["Users"],
)


@router.get("/me")
async def get_current_user(api_key: str = API_KEY_DEFAULT):
    async with db_helper.session_factory() as session:
        result = await session.execute(select(User).where(User.api_key == api_key))
        user = result.scalar_one_or_none()
        if not user:
            return {"result": False, "error": "Invalid API key"}
        return {
            "result": True,
            "user": {
                "id": user.id,
                "name": user.name,
                "followers": [],
                "following": [],
            },
        }
