"""Configuration loaded from environment variables."""

import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Config:
    twitter_bearer_token: str
    supabase_url: str
    supabase_key: str
    poll_interval_minutes: int = 30

    @classmethod
    def from_env(cls) -> "Config":
        token = os.environ.get("TWITTER_BEARER_TOKEN", "")
        if not token:
            raise EnvironmentError("TWITTER_BEARER_TOKEN is required")
        url = os.environ.get("SUPABASE_URL", "")
        if not url:
            raise EnvironmentError("SUPABASE_URL is required")
        key = os.environ.get("SUPABASE_KEY", "")
        if not key:
            raise EnvironmentError("SUPABASE_KEY is required")
        return cls(
            twitter_bearer_token=token,
            supabase_url=url,
            supabase_key=key,
            poll_interval_minutes=int(os.environ.get("POLL_INTERVAL_MINUTES", "30")),
        )
