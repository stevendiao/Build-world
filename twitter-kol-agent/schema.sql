-- Run this in your Supabase SQL Editor to create the required tables.

create table if not exists kols (
    user_id    text primary key,
    username   text unique not null,
    name       text not null,
    description text default '',
    followers  bigint default 0,
    following  bigint default 0,
    tweet_count bigint default 0,
    profile_image_url text default '',
    verified   boolean default false,
    updated_at timestamptz default now()
);

create table if not exists tweets (
    tweet_id   text primary key,
    author_id  text not null references kols(user_id),
    text       text not null,
    created_at timestamptz not null,
    likes      int default 0,
    retweets   int default 0,
    replies    int default 0,
    quotes     int default 0,
    impressions int default 0,
    is_retweet boolean default false,
    is_reply   boolean default false,
    lang       text default 'unknown',
    fetched_at timestamptz default now()
);

-- Index for fast queries by author and time
create index if not exists idx_tweets_author_time on tweets(author_id, created_at desc);
