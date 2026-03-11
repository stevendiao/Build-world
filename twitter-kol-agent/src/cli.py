"""CLI entry point for the KOL monitoring agent."""

import logging

import click

from .config import Config
from .agent import KolAgent


def _setup_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


@click.group()
@click.pass_context
def main(ctx: click.Context) -> None:
    """Twitter KOL Monitoring Agent"""
    _setup_logging()
    ctx.ensure_object(dict)
    ctx.obj["agent"] = KolAgent(Config.from_env())


@main.command()
@click.argument("username")
@click.pass_context
def add(ctx: click.Context, username: str) -> None:
    """Add a KOL to monitor (by Twitter username, without @)."""
    agent: KolAgent = ctx.obj["agent"]
    username = username.lstrip("@")
    if agent.add_kol(username):
        click.echo(f"Added @{username}")
    else:
        click.echo(f"Failed to add @{username}", err=True)
        raise SystemExit(1)


@main.command()
@click.argument("username")
@click.pass_context
def remove(ctx: click.Context, username: str) -> None:
    """Remove a KOL from monitoring."""
    agent: KolAgent = ctx.obj["agent"]
    agent.remove_kol(username.lstrip("@"))
    click.echo(f"Removed @{username}")


@main.command(name="list")
@click.pass_context
def list_kols(ctx: click.Context) -> None:
    """List all monitored KOLs."""
    agent: KolAgent = ctx.obj["agent"]
    kols = agent.list_kols()
    if not kols:
        click.echo("No KOLs configured yet. Use 'add' to start monitoring.")
        return
    for k in kols:
        click.echo(f"  @{k['username']:20s}  followers={k['followers']:>10,}")


@main.command()
@click.pass_context
def fetch(ctx: click.Context) -> None:
    """Fetch latest tweets from all monitored KOLs once."""
    agent: KolAgent = ctx.obj["agent"]
    results = agent.fetch_all()
    for username, count in results.items():
        status = f"{count} tweets" if count >= 0 else "ERROR"
        click.echo(f"  @{username}: {status}")


@main.command()
@click.pass_context
def run(ctx: click.Context) -> None:
    """Start the agent in continuous polling mode."""
    agent: KolAgent = ctx.obj["agent"]
    click.echo("Starting continuous monitoring (Ctrl+C to stop)...")
    try:
        agent.run_forever()
    except KeyboardInterrupt:
        click.echo("\nStopped.")


if __name__ == "__main__":
    main()
