"""Twitter API v2 client for fetching KOL tweets and profile data."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime, timezone

import tweepy

logger = logging.getLogger(__name__)

TWEET_FIELDS = [
    "created_at",
    "public_metrics",
    "referenced_tweets",
    "conversation_id",
    "lang",
]
USER_FIELDS = ["public_metrics", "description", "profile_image_url", "verified"]


@dataclass
class TweetData:
    tweet_id: str
    author_id: str
    text: str
    created_at: datetime
    likes: int
    retweets: int
    replies: int
    quotes: int
    impressions: int
    is_retweet: bool
    is_reply: bool
    lang: str


@dataclass
class UserProfile:
    user_id: str
    username: str
    name: str
    description: str
    followers: int
    following: int
    tweet_count: int
    profile_image_url: str
    verified: bool


class TwitterClient:
    """Thin wrapper around tweepy for the data we care about."""

    def __init__(self, bearer_token: str) -> None:
        self.client = tweepy.Client(bearer_token=bearer_token, wait_on_rate_limit=True)

    def get_user_by_username(self, username: str) -> UserProfile | None:
        resp = self.client.get_user(
            username=username, user_fields=USER_FIELDS
        )
        if resp.data is None:
            logger.warning("User not found: %s", username)
            return None
        u = resp.data
        pm = u.public_metrics
        return UserProfile(
            user_id=str(u.id),
            username=u.username,
            name=u.name,
            description=u.description or "",
            followers=pm["followers_count"],
            following=pm["following_count"],
            tweet_count=pm["tweet_count"],
            profile_image_url=u.profile_image_url or "",
            verified=getattr(u, "verified", False) or False,
        )

    def get_recent_tweets(
        self,
        user_id: str,
        since: datetime | None = None,
        max_results: int = 10,
    ) -> list[TweetData]:
        kwargs: dict = dict(
            id=user_id,
            tweet_fields=TWEET_FIELDS,
            max_results=max(5, min(max_results, 100)),
            exclude=["replies"],
        )
        if since:
            kwargs["start_time"] = since.astimezone(timezone.utc)

        resp = self.client.get_users_tweets(**kwargs)
        if not resp.data:
            return []

        tweets: list[TweetData] = []
        for t in resp.data:
            pm = t.public_metrics
            ref = t.referenced_tweets or []
            is_rt = any(r.type == "retweeted" for r in ref)
            is_reply = any(r.type == "replied_to" for r in ref)
            tweets.append(
                TweetData(
                    tweet_id=str(t.id),
                    author_id=str(user_id),
                    text=t.text,
                    created_at=t.created_at,
                    likes=pm["like_count"],
                    retweets=pm["retweet_count"],
                    replies=pm["reply_count"],
                    quotes=pm["quote_count"],
                    impressions=pm.get("impression_count", 0),
                    is_retweet=is_rt,
                    is_reply=is_reply,
                    lang=t.lang or "unknown",
                )
            )
        return tweets
