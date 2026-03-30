import logging
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from db.requests import (
    create_user, get_user_by_id, get_user_by_login,
    get_all_users, update_user_password, delete_user,
    create_bin, get_bin_by_id, get_all_bins,
    update_bin_location, delete_bin, get_bins_by_user,
    create_report, get_report_by_id, get_all_reports, delete_report
)

logger = logging.getLogger(__name__)

router = APIRouter()


# ── SCHEMAS ───────────────────────────────────────────────────────────────────

class UserCreate(BaseModel):
    login: str
    password: str

class UserUpdatePassword(BaseModel):
    password: str

class UserLogin(BaseModel):
    login: str
    password: str

class UserResponse(BaseModel):
    id: int
    login: str

    class Config:
        from_attributes = True

class LoginResponse(BaseModel):
    success: bool
    message: str
    user: UserResponse | None = None


class BinCreate(BaseModel):
    latitude: float
    longitude: float
    user_id: int

class BinUpdate(BaseModel):
    latitude: float
    longitude: float

class BinResponse(BaseModel):
    id: int
    latitude: float
    longitude: float
    user_id: int

    class Config:
        from_attributes = True


class ReportCreate(BaseModel):
    title: str
    description: str

class ReportResponse(BaseModel):
    id: int
    title: str
    description: str

    class Config:
        from_attributes = True


# ── USER ENDPOINTS ────────────────────────────────────────────────────────────

@router.post("/users", response_model=UserResponse, status_code=201)
async def handle_create_user(body: UserCreate):
    existing = await get_user_by_login(body.login)
    if existing:
        raise HTTPException(status_code=409, detail="Login already taken")
    return await create_user(body.login, body.password)


@router.post("/auth/login", response_model=LoginResponse)
async def handle_login(body: UserLogin):
    user = await get_user_by_login(body.login)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if user.password != body.password:
        raise HTTPException(status_code=401, detail="Wrong password")
    return LoginResponse(success=True, message="Logged in", user=user)


@router.get("/users", response_model=list[UserResponse])
async def handle_get_all_users():
    return await get_all_users()


@router.get("/users/{user_id}", response_model=UserResponse)
async def handle_get_user(user_id: int):
    user = await get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.patch("/users/{user_id}/password", response_model=UserResponse)
async def handle_update_password(user_id: int, body: UserUpdatePassword):
    user = await update_user_password(user_id, body.password)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.delete("/users/{user_id}", status_code=204)
async def handle_delete_user(user_id: int):
    deleted = await delete_user(user_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="User not found")


# ── BIN ENDPOINTS ─────────────────────────────────────────────────────────────

@router.post("/bins", response_model=BinResponse, status_code=201)
async def handle_create_bin(body: BinCreate):
    return await create_bin(body.latitude, body.longitude, body.user_id)


@router.get("/bins", response_model=list[BinResponse])
async def handle_get_all_bins():
    return await get_all_bins()


@router.get("/bins/{bin_id}", response_model=BinResponse)
async def handle_get_bin(bin_id: int):
    bin_ = await get_bin_by_id(bin_id)
    if not bin_:
        raise HTTPException(status_code=404, detail="Bin not found")
    return bin_


@router.get("/users/{user_id}/bins", response_model=list[BinResponse])
async def handle_get_user_bins(user_id: int):
    return await get_bins_by_user(user_id)


@router.patch("/bins/{bin_id}/location", response_model=BinResponse)
async def handle_update_bin(bin_id: int, body: BinUpdate):
    bin_ = await update_bin_location(bin_id, body.latitude, body.longitude)
    if not bin_:
        raise HTTPException(status_code=404, detail="Bin not found")
    return bin_


@router.delete("/bins/{bin_id}", status_code=204)
async def handle_delete_bin(bin_id: int):
    deleted = await delete_bin(bin_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Bin not found")


# ── REPORT ENDPOINTS ──────────────────────────────────────────────────────────

@router.post("/reports", response_model=ReportResponse, status_code=201)
async def handle_create_report(body: ReportCreate):
    return await create_report(body.title, body.description)


@router.get("/reports", response_model=list[ReportResponse])
async def handle_get_all_reports():
    return await get_all_reports()


@router.get("/reports/{report_id}", response_model=ReportResponse)
async def handle_get_report(report_id: int):
    report = await get_report_by_id(report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return report


@router.delete("/reports/{report_id}", status_code=204)
async def handle_delete_report(report_id: int):
    deleted = await delete_report(report_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Report