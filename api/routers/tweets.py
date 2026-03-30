from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from api.schemas import Tweet, User, TweetResponse, GetTweetsResponse, TweetCreate
from core.models import db_helper

router = APIRouter()


@router.post("/", response_model=TweetResponse)
async def create_tweet(
    data: TweetCreate,
    session: AsyncSession = Depends(db_helper.session_getter),
    api_key: str = Header(..., alias="api-key"),
):
    result = await session.execute(select(User).where(User.api_key == api_key))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
        )

    new_tweet = Tweet(tweet_data=data.tweet_data, author=user)
    session.add(new_tweet)
    await session.commit()
    return {
        "result": True,
        "tweet_id": new_tweet.id,
    }


@router.get("/", response_model=GetTweetsResponse)
async def get_tweets(session=Depends(db_helper.session_getter)):

    result = await session.execute(select(Tweet))
    tweets = result.scalars().all()
    tweets_response = []
    for t in tweets:
        tweets_response.append(
            {
                "id": t.id,
                "content": t.tweet_data,
                "attachments": [],  # Пока пусто — нет медиа
                "author": {"id": t.author.id, "name": t.author.name},
                "likes": [],  # Пока пусто — нет лайков
            }
        )

    return {"result": True, "tweets": tweets_response}


@router.delete("/{tweets_id}")
async def delete_tweets(
    session: AsyncSession = Depends(db_helper.session_getter),
    api_key: str = Header(..., alias="api-key"),
):
    pass
