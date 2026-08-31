from database.models import Base, User, GameStats, Question
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy import select, text

# Укажи свой пароль вместо 1234
DB_URL = "postgresql+asyncpg://postgres:1234@localhost:5432/hackathon_db"

engine = create_async_engine(DB_URL, echo=True)
async_session_maker = async_sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        # Migrate users table
        try:
            await conn.execute(
                text(
                    "ALTER TABLE users ADD COLUMN IF NOT EXISTS is_admin BOOLEAN DEFAULT FALSE;"
                )
            )
            await conn.execute(
                text(
                    "ALTER TABLE users ADD COLUMN IF NOT EXISTS is_main_admin BOOLEAN DEFAULT FALSE;"
                )
            )
            await conn.execute(
                text(
                    "ALTER TABLE player_profiles ADD COLUMN IF NOT EXISTS photo_id VARCHAR(255);"
                )
            )
            await conn.execute(
                text(
                    "ALTER TABLE team_profiles ADD COLUMN IF NOT EXISTS photo_id VARCHAR(255);"
                )
            )
            await conn.execute(
                text(
                    "ALTER TABLE users ADD COLUMN IF NOT EXISTS birth_date VARCHAR(20);"
                )
            )
            await conn.execute(
                text("ALTER TABLE users ADD COLUMN IF NOT EXISTS ege_score INTEGER;")
            )
            await conn.execute(
                text(
                    "ALTER TABLE users ADD COLUMN IF NOT EXISTS institute VARCHAR(100);"
                )
            )
            await conn.execute(
                text("ALTER TABLE users ADD COLUMN IF NOT EXISTS major VARCHAR(100);")
            )
            await conn.execute(
                text("ALTER TABLE users ADD COLUMN IF NOT EXISTS vk_link VARCHAR(200);")
            )
        except Exception as e:
            print(f"Migration error (might be expected if columns exist): {e}")

    # Set @cortisollll as main admin automatically
    async with async_session_maker() as session:
        stmt = select(User).where(User.username == "cortisollll")
        result = await session.execute(stmt)
        admin = result.scalars().first()
        if admin and not admin.is_main_admin:
            admin.is_admin = True
            admin.is_main_admin = True
            await session.commit()
            print("Set @cortisollll as main admin.")


# Mock function removed, users must register via /start.


async def get_or_create_game_stats(
    session: AsyncSession, user_id: int, game_name: str
) -> GameStats:
    stmt = select(GameStats).where(
        GameStats.user_id == user_id, GameStats.game_name == game_name
    )
    result = await session.execute(stmt)
    stats = result.scalars().first()

    if not stats:
        stats = GameStats(user_id=user_id, game_name=game_name, score=0, games_played=0)
        session.add(stats)
        await session.commit()

    return stats


async def update_game_score(
    session: AsyncSession,
    user_id: int,
    game_name: str,
    points: int,
    result_val: int = None,
):
    stats = await get_or_create_game_stats(session, user_id, game_name)
    stats.score += points
    stats.games_played += 1

    if result_val is not None:
        if stats.best_result is None or result_val < stats.best_result:
            stats.best_result = result_val

    await session.commit()
    return stats


async def get_all_admins(session: AsyncSession):
    stmt = select(User).where(User.is_admin == True)
    result = await session.execute(stmt)
    return result.scalars().all()
