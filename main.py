from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, Query
from fastapi.staticfiles import StaticFiles
from fastapi import Request
from sqlalchemy import select
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse

from api import router as router_v1
from api.schemas import User
from core.config import API_KEY_DEFAULT, settings
from core.models import db_helper
from core.models import Base


@asynccontextmanager
async def lifespan(app: FastAPI):
    # startup
    async with db_helper.engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

        async with db_helper.session_factory() as session:
            async with session.begin():
                # Проверяем, есть ли уже пользователь с api_key = "test"
                result = await session.execute(
                    select(User).where(User.api_key == API_KEY_DEFAULT)
                )
                user = result.scalar_one_or_none()
                if not user:
                    test_user = User(name="Test User", api_key=API_KEY_DEFAULT)
                    session.add(test_user)

    yield
    # shutdown
    await db_helper.dispose()


app = FastAPI(lifespan=lifespan)
app.include_router(router_v1, prefix=settings.api_prefix)


# Монтируем статические файлы
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="static")


@app.get("/", response_class=HTMLResponse)
async def serve_spa(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")


if __name__ == "__main__":
    uvicorn.run("main:app", reload=True)
