
import asyncio
import sys

from sqlalchemy import select

from app.db.session import AsyncSessionLocal, engine
from app.models.team import Team
from app.models.player import Player
from app.models.match import Match
from app.models.match_player import MatchPlayer
from app.models.innings import Innings


INDIA_PLAYERS = [
    ("Rohit Sharma", "batter"),
    ("Shubman Gill", "batter"),
    ("Virat Kohli", "batter"),
    ("Suryakumar Yadav", "batter"),
    ("Rishabh Pant", "wicketkeeper"),
    ("Hardik Pandya", "all_rounder"),
    ("Ravindra Jadeja", "all_rounder"),
    ("Axar Patel", "all_rounder"),
    ("Kuldeep Yadav", "bowler"),
    ("Jasprit Bumrah", "bowler"),
    ("Mohammed Siraj", "bowler"),
]

AUSTRALIA_PLAYERS = [
    ("Travis Head", "batter"),
    ("David Warner", "batter"),
    ("Mitchell Marsh", "all_rounder"),
    ("Glenn Maxwell", "all_rounder"),
    ("Marcus Stoinis", "all_rounder"),
    ("Tim David", "batter"),
    ("Matthew Wade", "wicketkeeper"),
    ("Pat Cummins", "bowler"),
    ("Mitchell Starc", "bowler"),
    ("Adam Zampa", "bowler"),
    ("Josh Hazlewood", "bowler"),
]


async def get_or_create_team(db, name, short_name):
    result = await db.execute(
        select(Team).where(
            Team.short_name == short_name
        )
    )

    team = result.scalar_one_or_none()

    if team is None:
        team = Team(
            name=name,
            short_name=short_name,
        )

        db.add(team)
        await db.flush()

    return team


async def get_or_create_player(
    db, team_id, name, role
):
    result = await db.execute(
        select(Player).where(
            Player.team_id == team_id,
            Player.name == name,
        )
    )

    player = result.scalar_one_or_none()

    if player is None:
        player = Player(
            team_id=team_id,
            name=name,
            role=role,
        )

        db.add(player)
        await db.flush()

    return player


async def add_match_player(
    db, match_id, player, captain=False
):
    existing = await db.get(
        MatchPlayer,
        (match_id, player.id),
    )

    if existing is None:
        db.add(
            MatchPlayer(
                match_id=match_id,
                player_id=player.id,
                is_playing=True,
                is_captain=captain,
                is_wicketkeeper=(
                    player.role == "wicketkeeper"
                ),
            )
        )


async def seed_demo():

    async with AsyncSessionLocal() as db:

        async with db.begin():

            existing_match = await db.get(
                Match, "demo"
            )

            if existing_match is not None:
                print("Demo match already exists.")
                print("Existing match state preserved.")
                return

            # 1. Create teams

            india = await get_or_create_team(
                db, "India", "IND"
            )

            australia = await get_or_create_team(
                db, "Australia", "AUS"
            )

            print("Teams ready.")

            # 2. Create players

            india_players = []
            australia_players = []

            for name, role in INDIA_PLAYERS:
                player = await get_or_create_player(
                    db, india.id, name, role
                )

                india_players.append(player)

            for name, role in AUSTRALIA_PLAYERS:
                player = await get_or_create_player(
                    db, australia.id, name, role
                )

                australia_players.append(player)

            print("22 players ready.")

            # 3. Create demo match

            match = Match(
                id="demo",
                title="India vs Australia",
                team_a_id=india.id,
                team_b_id=australia.id,
                venue="Wankhede Stadium, Mumbai",
                match_format="T20",
                status="live",
                overs_per_innings=20,
                last_seq=0,
                cycle_number=1,
                is_demo=True,
            )

            db.add(match)
            await db.flush()

            print("Demo match created.")

            # 4. Assign playing XI

            for player in india_players:
                await add_match_player(
                    db,
                    match.id,
                    player,
                    captain=(
                        player.name == "Rohit Sharma"
                    ),
                )

            for player in australia_players:
                await add_match_player(
                    db,
                    match.id,
                    player,
                    captain=(
                        player.name == "Pat Cummins"
                    ),
                )

            await db.flush()

            print("Playing XI assigned.")

            # 5. Initialize first innings

            opening_bowler = next(
                player
                for player in australia_players
                if player.name == "Mitchell Starc"
            )

            innings = Innings(
                match_id=match.id,
                cycle_number=1,
                innings_number=1,
                batting_team_id=india.id,
                bowling_team_id=australia.id,
                total_runs=0,
                wickets=0,
                legal_balls=0,
                extras=0,
                striker_id=india_players[0].id,
                non_striker_id=india_players[1].id,
                bowler_id=opening_bowler.id,
                is_completed=False,
            )

            db.add(innings)

        print("Database transaction committed.")

        print("------------------------------")
        print("DEMO MATCH SEEDED SUCCESSFULLY")
        print("Match ID: demo")
        print("India vs Australia")
        print("Format: T20")
        print("Score: 0/0")
        print("Overs: 0.0")
        print("Cycle: 1")
        print("------------------------------")


async def main():
    try:
        await seed_demo()
    finally:
        await engine.dispose()


if __name__ == "__main__":
    if sys.platform == "win32":
        asyncio.run(
            main(),
            loop_factory=asyncio.SelectorEventLoop,
        )
    else:
        asyncio.run(main())
