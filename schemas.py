from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Games(BaseModel):
    title: str
    description: Optional[str]=None
    cover_image_url: Optional[str]=None
    genres: Optional[str]=None
    platforms: Optional[str]=None
    developer: Optional[str]=None
    publisher: Optional[str]=None
    release_date_dt: Optional[Any]=None
    average_score: Optional[float]=None
    review_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadGames(BaseModel):
    title: str
    description: Optional[str]=None
    cover_image_url: Optional[str]=None
    genres: Optional[str]=None
    platforms: Optional[str]=None
    developer: Optional[str]=None
    publisher: Optional[str]=None
    release_date_dt: Optional[Any]=None
    average_score: Optional[float]=None
    review_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ReviewVotes(BaseModel):
    review_id: int
    user_id: int
    is_helpful: int
    created_at_dt: Optional[Any]=None


class ReadReviewVotes(BaseModel):
    review_id: int
    user_id: int
    is_helpful: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Reviews(BaseModel):
    user_id: int
    game_id: int
    score: int
    body: Optional[str]=None
    contains_spoilers: Optional[Union[int, float]]=None
    helpful_votes: Optional[Union[int, float]]=None
    unhelpful_votes: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadReviews(BaseModel):
    user_id: int
    game_id: int
    score: int
    body: Optional[str]=None
    contains_spoilers: Optional[Union[int, float]]=None
    helpful_votes: Optional[Union[int, float]]=None
    unhelpful_votes: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserFollows(BaseModel):
    follower_id: int
    following_id: int
    created_at_dt: Optional[Any]=None


class ReadUserFollows(BaseModel):
    follower_id: int
    following_id: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: int
    username: str
    avatar_url: Optional[str]=None
    bio: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: int
    username: str
    avatar_url: Optional[str]=None
    bio: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class WishlistItems(BaseModel):
    user_id: int
    game_id: int
    status: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadWishlistItems(BaseModel):
    user_id: int
    game_id: int
    status: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostReviewVotes(BaseModel):
    review_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    is_helpful: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGames(BaseModel):
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    cover_image_url: Optional[str]=None
    genres: Optional[str]=None
    platforms: Optional[str]=None
    developer: Optional[str]=None
    publisher: Optional[str]=None
    release_date_dt: Optional[str]=None
    average_score: Optional[Any]=None
    review_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGamesId(BaseModel):
    id: str = Field(..., max_length=100)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    cover_image_url: Optional[str]=None
    genres: Optional[str]=None
    platforms: Optional[str]=None
    developer: Optional[str]=None
    publisher: Optional[str]=None
    release_date_dt: Optional[str]=None
    average_score: Optional[Any]=None
    review_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    username: str = Field(..., max_length=50)
    avatar_url: Optional[str]=None
    bio: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    username: str = Field(..., max_length=50)
    avatar_url: Optional[str]=None
    bio: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostWishlistItems(BaseModel):
    user_id: Union[int, float] = Field(...)
    game_id: Union[int, float] = Field(...)
    status: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWishlistItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    game_id: Union[int, float] = Field(...)
    status: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserFollows(BaseModel):
    follower_id: Union[int, float] = Field(...)
    following_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserFollowsId(BaseModel):
    id: str = Field(..., max_length=100)
    follower_id: Union[int, float] = Field(...)
    following_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostReviews(BaseModel):
    user_id: Union[int, float] = Field(...)
    game_id: Union[int, float] = Field(...)
    score: Union[int, float] = Field(...)
    body: Optional[str]=None
    contains_spoilers: Optional[Union[int, float]]=None
    helpful_votes: Optional[Union[int, float]]=None
    unhelpful_votes: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReviewsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    game_id: Union[int, float] = Field(...)
    score: Union[int, float] = Field(...)
    body: Optional[str]=None
    contains_spoilers: Optional[Union[int, float]]=None
    helpful_votes: Optional[Union[int, float]]=None
    unhelpful_votes: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReviewVotesId(BaseModel):
    id: str = Field(..., max_length=100)
    review_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    is_helpful: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetReviewVotesIdQueryParams(BaseModel):
    """Query parameter validation for get_review_votes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGamesIdQueryParams(BaseModel):
    """Query parameter validation for get_games_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGamesIdQueryParams(BaseModel):
    """Query parameter validation for delete_games_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWishlistItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_wishlist_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWishlistItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_wishlist_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserFollowsIdQueryParams(BaseModel):
    """Query parameter validation for get_user_follows_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetReviewsIdQueryParams(BaseModel):
    """Query parameter validation for get_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReviewsIdQueryParams(BaseModel):
    """Query parameter validation for delete_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReviewVotesIdQueryParams(BaseModel):
    """Query parameter validation for delete_review_votes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserFollowsIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_follows_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
