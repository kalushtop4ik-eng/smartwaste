import logging
from sqlalchemy import select
from db.models import async_session, User, Bin, Report

logger = logging.getLogger(__name__)


# ── USER ──────────────────────────────────────────────────────────────────────

async def create_user(login: str, password: str) -> User:
    async with async_session() as session:
        user = User(login=login, password=password)
        session.add(user)
        await session.commit()
        await session.refresh(user)
        logger.info(f"Created user: {user.login}")
        return user


async def get_user_by_id(user_id: int) -> User | None:
    async with async_session() as session:
        result = await session.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()


async def get_user_by_login(login: str) -> User | None:
    async with async_session() as session:
        result = await session.execute(select(User).where(User.login == login))
        return result.scalar_one_or_none()


async def get_all_users() -> list[User]:
    async with async_session() as session:
        result = await session.execute(select(User))
        return list(result.scalars().all())


async def update_user_password(user_id: int, new_password: str) -> User | None:
    async with async_session() as session:
        result = await session.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if not user:
            return None
        user.password = new_password
        await session.commit()
        await session.refresh(user)
        logger.info(f"Updated password for user: {user.login}")
        return user


async def delete_user(user_id: int) -> bool:
    async with async_session() as session:
        result = await session.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if not user:
            return False
        await session.delete(user)
        await session.commit()
        logger.info(f"Deleted user id: {user_id}")
        return True


# ── BIN ───────────────────────────────────────────────────────────────────────

async def create_bin(latitude: float, longitude: float, user_id: int) -> Bin:
    async with async_session() as session:
        bin_ = Bin(latitude=latitude, longitude=longitude, user_id=user_id)
        session.add(bin_)
        await session.commit()
        await session.refresh(bin_)
        return bin_
    

async def get_bin_by_id(bin_id: int) -> Bin | None:
    async with async_session() as session:
        result = await session.execute(select(Bin).where(Bin.id == bin_id))
        return result.scalar_one_or_none()


async def get_bins_by_user(user_id: int) -> list[Bin]:
    async with async_session() as session:
        result = await session.execute(select(Bin).where(Bin.user_id == user_id))
        return list(result.scalars().all())


async def get_all_bins() -> list[Bin]:
    async with async_session() as session:
        result = await session.execute(select(Bin))
        return list(result.scalars().all())


async def update_bin_location(bin_id: int, latitude: float, longitude: float) -> Bin | None:
    async with async_session() as session:
        result = await session.execute(select(Bin).where(Bin.id == bin_id))
        bin_ = result.scalar_one_or_none()
        if not bin_:
            return None
        bin_.latitude = latitude
        bin_.longitude = longitude
        await session.commit()
        await session.refresh(bin_)
        logger.info(f"Updated bin id: {bin_id} to ({latitude}, {longitude})")
        return bin_


async def delete_bin(bin_id: int) -> bool:
    async with async_session() as session:
        result = await session.execute(select(Bin).where(Bin.id == bin_id))
        bin_ = result.scalar_one_or_none()
        if not bin_:
            return False
        await session.delete(bin_)
        await session.commit()
        logger.info(f"Deleted bin id: {bin_id}")
        return True
    
# ── REPORT ────────────────────────────────────────────────────────────────────

async def create_report(title: str, description: str) -> Report:
    async with async_session() as session:
        report = Report(title=title, description=description)
        session.add(report)
        await session.commit()
        await session.refresh(report)
        logger.info(f"Created report: {report.title}")
        return report


async def get_report_by_id(report_id: int) -> Report | None:
    async with async_session() as session:
        result = await session.execute(select(Report).where(Report.id == report_id))
        return result.scalar_one_or_none()


async def get_all_reports() -> list[Report]:
    async with async_session() as session:
        result = await session.execute(select(Report))
        return list(result.scalars().all())


async def delete_report(report_id: int) -> bool:
    async with async_session() as session:
        result = await session.execute(select(Report).where(Report.id == report_id))
        report = result.scalar_one_or_none()
        if not report:
            return False
        await session.delete(report)
        await session.commit()
        return True