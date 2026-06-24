from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def get_review_votes(
    request: Request,
    db: Session,
):

    query = db.query(models.ReviewVotes)

    review_votes_all = query.all()
    review_votes_all = (
        [new_data.to_dict() for new_data in review_votes_all]
        if review_votes_all
        else review_votes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"review_votes_all": review_votes_all},
    }
    return res


async def get_review_votes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ReviewVotes)
    query = query.filter(and_(models.ReviewVotes.id == id))

    review_votes_one = query.first()

    review_votes_one = (
        (
            review_votes_one.to_dict()
            if hasattr(review_votes_one, "to_dict")
            else vars(review_votes_one)
        )
        if review_votes_one
        else review_votes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"review_votes_one": review_votes_one},
    }
    return res


async def post_review_votes(
    request: Request,
    db: Session,
    raw_data: schemas.PostReviewVotes,
):
    review_id: Union[int, float] = raw_data.review_id
    user_id: Union[int, float] = raw_data.user_id
    is_helpful: Union[int, float] = raw_data.is_helpful
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "review_id": review_id,
        "is_helpful": is_helpful,
        "created_at_dt": created_at_dt,
    }
    new_review_votes = models.ReviewVotes(**record_to_be_added)
    db.add(new_review_votes)
    db.commit()
    db.refresh(new_review_votes)
    review_votes_inserted_record = new_review_votes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"review_votes_inserted_record": review_votes_inserted_record},
    }
    return res


async def get_games(
    request: Request,
    db: Session,
):

    query = db.query(models.Games)

    games_all = query.all()
    games_all = (
        [new_data.to_dict() for new_data in games_all] if games_all else games_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"games_all": games_all},
    }
    return res


async def get_games_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Games)
    query = query.filter(and_(models.Games.id == id))

    games_one = query.first()

    games_one = (
        (games_one.to_dict() if hasattr(games_one, "to_dict") else vars(games_one))
        if games_one
        else games_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"games_one": games_one},
    }
    return res


async def post_games(
    request: Request,
    db: Session,
    raw_data: schemas.PostGames,
):
    title: str = raw_data.title
    description: str = raw_data.description
    cover_image_url: str = raw_data.cover_image_url
    genres: str = raw_data.genres
    platforms: str = raw_data.platforms
    developer: str = raw_data.developer
    publisher: str = raw_data.publisher
    release_date_dt: str = convert_to_datetime(raw_data.release_date_dt)
    average_score: float = raw_data.average_score
    review_count: Union[int, float] = raw_data.review_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "genres": genres,
        "developer": developer,
        "platforms": platforms,
        "publisher": publisher,
        "description": description,
        "review_count": review_count,
        "average_score": average_score,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "cover_image_url": cover_image_url,
        "release_date_dt": release_date_dt,
    }
    new_games = models.Games(**record_to_be_added)
    db.add(new_games)
    db.commit()
    db.refresh(new_games)
    games_inserted_record = new_games.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"games_inserted_record": games_inserted_record},
    }
    return res


async def put_games_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGamesId,
):
    id: str = raw_data.id
    title: str = raw_data.title
    description: str = raw_data.description
    cover_image_url: str = raw_data.cover_image_url
    genres: str = raw_data.genres
    platforms: str = raw_data.platforms
    developer: str = raw_data.developer
    publisher: str = raw_data.publisher
    release_date_dt: str = convert_to_datetime(raw_data.release_date_dt)
    average_score: float = raw_data.average_score
    review_count: Union[int, float] = raw_data.review_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Games)
    query = query.filter(and_(models.Games.id == id))
    games_edited_record = query.first()

    if games_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "genres": genres,
            "developer": developer,
            "platforms": platforms,
            "publisher": publisher,
            "description": description,
            "review_count": review_count,
            "average_score": average_score,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "cover_image_url": cover_image_url,
            "release_date_dt": release_date_dt,
        }.items():
            setattr(games_edited_record, key, value)

        db.commit()

        db.refresh(games_edited_record)

        games_edited_record = (
            games_edited_record.to_dict()
            if hasattr(games_edited_record, "to_dict")
            else vars(games_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"games_edited_record": games_edited_record},
    }
    return res


async def delete_games_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Games)
    query = query.filter(and_(models.Games.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        games_deleted = record_to_delete.to_dict()
    else:
        games_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"games_deleted": games_deleted},
    }
    return res


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
    }
    return res


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    username: str = raw_data.username
    avatar_url: str = raw_data.avatar_url
    bio: str = raw_data.bio
    role: str = raw_data.role
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "bio": bio,
        "role": role,
        "user_id": user_id,
        "username": username,
        "avatar_url": avatar_url,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
    }
    return res


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    username: str = raw_data.username
    avatar_url: str = raw_data.avatar_url
    bio: str = raw_data.bio
    role: str = raw_data.role
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "bio": bio,
            "role": role,
            "user_id": user_id,
            "username": username,
            "avatar_url": avatar_url,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
    }
    return res


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
    }
    return res


async def get_wishlist_items(
    request: Request,
    db: Session,
):

    query = db.query(models.WishlistItems)

    wishlist_items_all = query.all()
    wishlist_items_all = (
        [new_data.to_dict() for new_data in wishlist_items_all]
        if wishlist_items_all
        else wishlist_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wishlist_items_all": wishlist_items_all},
    }
    return res


async def get_wishlist_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WishlistItems)
    query = query.filter(and_(models.WishlistItems.id == id))

    wishlist_items_one = query.first()

    wishlist_items_one = (
        (
            wishlist_items_one.to_dict()
            if hasattr(wishlist_items_one, "to_dict")
            else vars(wishlist_items_one)
        )
        if wishlist_items_one
        else wishlist_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wishlist_items_one": wishlist_items_one},
    }
    return res


async def post_wishlist_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostWishlistItems,
):
    user_id: Union[int, float] = raw_data.user_id
    game_id: Union[int, float] = raw_data.game_id
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "game_id": game_id,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_wishlist_items = models.WishlistItems(**record_to_be_added)
    db.add(new_wishlist_items)
    db.commit()
    db.refresh(new_wishlist_items)
    wishlist_items_inserted_record = new_wishlist_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wishlist_items_inserted_record": wishlist_items_inserted_record},
    }
    return res


async def put_wishlist_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWishlistItemsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    game_id: Union[int, float] = raw_data.game_id
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.WishlistItems)
    query = query.filter(and_(models.WishlistItems.id == id))
    wishlist_items_edited_record = query.first()

    if wishlist_items_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "game_id": game_id,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(wishlist_items_edited_record, key, value)

        db.commit()

        db.refresh(wishlist_items_edited_record)

        wishlist_items_edited_record = (
            wishlist_items_edited_record.to_dict()
            if hasattr(wishlist_items_edited_record, "to_dict")
            else vars(wishlist_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wishlist_items_edited_record": wishlist_items_edited_record},
    }
    return res


async def delete_wishlist_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WishlistItems)
    query = query.filter(and_(models.WishlistItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        wishlist_items_deleted = record_to_delete.to_dict()
    else:
        wishlist_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wishlist_items_deleted": wishlist_items_deleted},
    }
    return res


async def get_user_follows(
    request: Request,
    db: Session,
):

    query = db.query(models.UserFollows)

    user_follows_all = query.all()
    user_follows_all = (
        [new_data.to_dict() for new_data in user_follows_all]
        if user_follows_all
        else user_follows_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_follows_all": user_follows_all},
    }
    return res


async def get_user_follows_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserFollows)
    query = query.filter(and_(models.UserFollows.id == id))

    user_follows_one = query.first()

    user_follows_one = (
        (
            user_follows_one.to_dict()
            if hasattr(user_follows_one, "to_dict")
            else vars(user_follows_one)
        )
        if user_follows_one
        else user_follows_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_follows_one": user_follows_one},
    }
    return res


async def post_user_follows(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserFollows,
):
    follower_id: Union[int, float] = raw_data.follower_id
    following_id: Union[int, float] = raw_data.following_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "follower_id": follower_id,
        "following_id": following_id,
        "created_at_dt": created_at_dt,
    }
    new_user_follows = models.UserFollows(**record_to_be_added)
    db.add(new_user_follows)
    db.commit()
    db.refresh(new_user_follows)
    user_follows_inserted_record = new_user_follows.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_follows_inserted_record": user_follows_inserted_record},
    }
    return res


async def put_user_follows_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserFollowsId,
):
    id: str = raw_data.id
    follower_id: Union[int, float] = raw_data.follower_id
    following_id: Union[int, float] = raw_data.following_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UserFollows)
    query = query.filter(and_(models.UserFollows.id == id))
    user_follows_edited_record = query.first()

    if user_follows_edited_record:
        for key, value in {
            "id": id,
            "follower_id": follower_id,
            "following_id": following_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(user_follows_edited_record, key, value)

        db.commit()

        db.refresh(user_follows_edited_record)

        user_follows_edited_record = (
            user_follows_edited_record.to_dict()
            if hasattr(user_follows_edited_record, "to_dict")
            else vars(user_follows_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_follows_edited_record": user_follows_edited_record},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_reviews(
    request: Request,
    db: Session,
):

    query = db.query(models.Reviews)

    reviews_all = query.all()
    reviews_all = (
        [new_data.to_dict() for new_data in reviews_all] if reviews_all else reviews_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_all": reviews_all},
    }
    return res


async def get_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))

    reviews_one = query.first()

    reviews_one = (
        (
            reviews_one.to_dict()
            if hasattr(reviews_one, "to_dict")
            else vars(reviews_one)
        )
        if reviews_one
        else reviews_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_one": reviews_one},
    }
    return res


async def post_reviews(
    request: Request,
    db: Session,
    raw_data: schemas.PostReviews,
):
    user_id: Union[int, float] = raw_data.user_id
    game_id: Union[int, float] = raw_data.game_id
    score: Union[int, float] = raw_data.score
    body: str = raw_data.body
    contains_spoilers: Union[int, float] = raw_data.contains_spoilers
    helpful_votes: Union[int, float] = raw_data.helpful_votes
    unhelpful_votes: Union[int, float] = raw_data.unhelpful_votes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "body": body,
        "score": score,
        "game_id": game_id,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "helpful_votes": helpful_votes,
        "updated_at_dt": updated_at_dt,
        "unhelpful_votes": unhelpful_votes,
        "contains_spoilers": contains_spoilers,
    }
    new_reviews = models.Reviews(**record_to_be_added)
    db.add(new_reviews)
    db.commit()
    db.refresh(new_reviews)
    reviews_inserted_record = new_reviews.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_inserted_record": reviews_inserted_record},
    }
    return res


async def put_reviews_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReviewsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    game_id: Union[int, float] = raw_data.game_id
    score: Union[int, float] = raw_data.score
    body: str = raw_data.body
    contains_spoilers: Union[int, float] = raw_data.contains_spoilers
    helpful_votes: Union[int, float] = raw_data.helpful_votes
    unhelpful_votes: Union[int, float] = raw_data.unhelpful_votes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))
    reviews_edited_record = query.first()

    if reviews_edited_record:
        for key, value in {
            "id": id,
            "body": body,
            "score": score,
            "game_id": game_id,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "helpful_votes": helpful_votes,
            "updated_at_dt": updated_at_dt,
            "unhelpful_votes": unhelpful_votes,
            "contains_spoilers": contains_spoilers,
        }.items():
            setattr(reviews_edited_record, key, value)

        db.commit()

        db.refresh(reviews_edited_record)

        reviews_edited_record = (
            reviews_edited_record.to_dict()
            if hasattr(reviews_edited_record, "to_dict")
            else vars(reviews_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_edited_record": reviews_edited_record},
    }
    return res


async def delete_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        reviews_deleted = record_to_delete.to_dict()
    else:
        reviews_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_deleted": reviews_deleted},
    }
    return res


async def put_review_votes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReviewVotesId,
):
    id: str = raw_data.id
    review_id: Union[int, float] = raw_data.review_id
    user_id: Union[int, float] = raw_data.user_id
    is_helpful: Union[int, float] = raw_data.is_helpful
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ReviewVotes)
    query = query.filter(and_(models.ReviewVotes.id == id))
    review_votes_edited_record = query.first()

    if review_votes_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "review_id": review_id,
            "is_helpful": is_helpful,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(review_votes_edited_record, key, value)

        db.commit()

        db.refresh(review_votes_edited_record)

        review_votes_edited_record = (
            review_votes_edited_record.to_dict()
            if hasattr(review_votes_edited_record, "to_dict")
            else vars(review_votes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"review_votes_edited_record": review_votes_edited_record},
    }
    return res


async def delete_review_votes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ReviewVotes)
    query = query.filter(and_(models.ReviewVotes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        review_votes_deleted = record_to_delete.to_dict()
    else:
        review_votes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"review_votes_deleted": review_votes_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """9V1yFYbnKBD_N4af5BSImx3terwpRFyuopg41ss5J_0=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def delete_user_follows_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserFollows)
    query = query.filter(and_(models.UserFollows.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_follows_deleted = record_to_delete.to_dict()
    else:
        user_follows_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_follows_deleted": user_follows_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJrYXZ5YXNocmVlMDc1NkBnbWFpbC5jb20iLCAidXNlcl9pZCI6ICJhZjI4ZWFkYTc1OGU0YTNhYTcwOGRmNjkwOTcxZDA0ZCIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJLYXZ5YSIsICJzaWdudXBfcXVlc3Rpb24iOiAzLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4MjkxNzg2OSwgImV4cGlyeV90aW1lIjogMTc4MjkxNzg2OX11z5ohsDE91SelWlzQAVBdAYjkxL6kFKBObzcB3LJ_gaPLJOMzkS_J3tGRIET3zIwUDruOR98hoIfUxNup3J8H",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_1294cb0cba1f4e1faab20d2088e1be09",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """9V1yFYbnKBD_N4af5BSImx3terwpRFyuopg41ss5J_0="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """9V1yFYbnKBD_N4af5BSImx3terwpRFyuopg41ss5J_0="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res
