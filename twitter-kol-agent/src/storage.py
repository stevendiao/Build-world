"""Supabase storage layer for KOL data."""

from __future__ import annotations

import logging
from datetime import datetime, timezone

from supabase import create_client, Client

from .twitter_client import TweetData, UserProfile

logger = logging.getLogger(__name__)


class Storage:
    """Persist KOL profiles and tweets into Supabase."""

    def __init__(self, url: str, key: str) -> None:
        self.db: Client = create_client(url, key)

    # ── KOL list management ─────────────────────────────────────────

    def upsert_kol(self, profile: UserProfile) -> None:
        self.db.table("kols").upsert(
            {
                "user_id": profile.user_id,
                "username": profile.username,
                "name": profile.name,
                "description": profile.description,
                "followers": profile.followers,
                "following": profile.following,
                "tweet_count": profile.tweet_count,
                "profile_image_url": profile.profile_image_url,
                "verified": profile.verified,
                "updated_at": datetime.now(timezone.utc).isoformat(),
            },
            on_conflict="user_id",
        ).execute()

    def remove_kol(self, username: str) -> None:
        self.db.table("kols").delete().eq("username", username).execute()

    def list_kols(self) -> list[dict]:
        resp = self.db.table("kols").select("*").execute()
        return resp.data

    # ── Tweet storage ───────────────────────────────────────────────

    def save_tweets(self, tweets: list[TweetData]) -> int:
        if not tweets:
            return 0
        rows = [
            {
                "tweet_id": t.tweet_id,
                "author_id": t.author_id,
                "text": t.text,
                "created_at": t.created_at.isoformat(),
                "likes": t.likes,
                "retweets": t.retweets,
                "replies": t.replies,
                "quotes": t.quotes,
                "impressions": t.impressions,
                "is_retweet": t.is_retweet,
                "is_reply": t.is_reply,
                "lang": t.lang,
            }
            for t in tweets
        ]
        self.db.table("tweets").upsert(
            rows, on_conflict="tweet_id"
        ).execute()
        return len(rows)

    # ── Query helpers ───────────────────────────────────────────────

    def get_latest_tweet_time(self, user_id: str) -> datetime | None:
        resp = (
            self.db.table("tweets")
            .select("created_at")
            .eq("author_id", user_id)
            .order("created_at", desc=True)
            .limit(1)
            .execute()
        )
        if resp.data:
            return datetime.fromisoformat(resp.data[0]["created_at"])
        return None
