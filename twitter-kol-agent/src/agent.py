"""Core KOL monitoring agent – orchestrates fetching and storing."""

from __future__ import annotations

import logging
import time

import schedule

from .config import Config
from .twitter_client import TwitterClient
from .storage import Storage

logger = logging.getLogger(__name__)


class KolAgent:
    def __init__(self, config: Config) -> None:
        self.config = config
        self.twitter = TwitterClient(config.twitter_bearer_token)
        self.storage = Storage(config.supabase_url, config.supabase_key)

    # ── KOL management ──────────────────────────────────────────────

    def add_kol(self, username: str) -> bool:
        """Add a KOL to the monitoring list by Twitter username."""
        profile = self.twitter.get_user_by_username(username)
        if profile is None:
            logger.error("Could not find Twitter user: %s", username)
            return False
        self.storage.upsert_kol(profile)
        logger.info("Added KOL: @%s (id=%s)", profile.username, profile.user_id)
        return True

    def remove_kol(self, username: str) -> None:
        self.storage.remove_kol(username)
        logger.info("Removed KOL: @%s", username)

    def list_kols(self) -> list[dict]:
        return self.storage.list_kols()

    # ── Fetching ────────────────────────────────────────────────────

    def fetch_one(self, kol: dict) -> int:
        """Fetch new tweets for a single KOL. Returns count of new tweets."""
        user_id = kol["user_id"]
        username = kol["username"]
        since = self.storage.get_latest_tweet_time(user_id)

        tweets = self.twitter.get_recent_tweets(user_id, since=since)
        if not tweets:
            logger.info("@%s: no new tweets", username)
            return 0

        saved = self.storage.save_tweets(tweets)
        logger.info("@%s: saved %d tweets", username, saved)

        # Refresh profile stats while we're at it
        profile = self.twitter.get_user_by_username(username)
        if profile:
            self.storage.upsert_kol(profile)

        return saved

    def fetch_all(self) -> dict[str, int]:
        """Fetch new tweets for every tracked KOL."""
        kols = self.storage.list_kols()
        if not kols:
            logger.warning("No KOLs configured – nothing to fetch")
            return {}

        results: dict[str, int] = {}
        for kol in kols:
            try:
                results[kol["username"]] = self.fetch_one(kol)
            except Exception:
                logger.exception("Error fetching @%s", kol["username"])
                results[kol["username"]] = -1
        return results

    # ── Scheduler ───────────────────────────────────────────────────

    def run_forever(self) -> None:
        """Run the agent on a schedule, polling every N minutes."""
        interval = self.config.poll_interval_minutes
        logger.info("Starting KOL agent – polling every %d minutes", interval)

        # Run once immediately on startup
        self.fetch_all()

        schedule.every(interval).minutes.do(self.fetch_all)
        while True:
            schedule.run_pending()
            time.sleep(1)
