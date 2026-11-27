import os
import secrets
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, EmailStr, Field

from db import db
from email_service import send_reset_email, send_verification_email

JWT_ALGORITHM = "HS256"
router = APIRouter(prefix="/auth", tags=["auth"])

FRONTEND_URL = os.environ.get("FRONTEND_URL", "http://localhost:3000")


def _secret() -> str:
    return os.environ["JWT_SECRET"]


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))
    except Exception:
        return False


def create_access_token(user_id: str, email: str) -> str:
    payload = {"sub": user_id, "email": email, "type": "access",
               "exp": datetime.now(timezone.utc) + timedelta(minutes=30)}
    return jwt.encode(payload, _secret(), algorithm=JWT_ALGORITHM)


def create_refresh_token(user_id: str) -> str:
    payload = {"sub": user_id, "type": "refresh",
               "exp": datetime.now(timezone.utc) + timedelta(days=7)}
    return jwt.encode(payload, _secret(), algorithm=JWT_ALGORITHM)


def _set_cookies(response: Response, access: str, refresh: str):
    response.set_cookie("access_token", access, httponly=True, secure=True,
                        samesite="none", max_age=1800, path="/")
    response.set_cookie("refresh_token", refresh, httponly=True, secure=True,
                        samesite="none", max_age=604800, path="/")


def _public_user(user: dict) -> dict:
    return {
        "id": str(user["_id"]),
        "email": user["email"],
        "name": user.get("name", ""),
        "role": user.get("role", "user"),
        "email_verified": user.get("email_verified", False),
        "consent_accepted": user.get("consent_accepted", False),
        "created_at": user.get("created_at"),
    }


async def get_current_user(request: Request) -> dict:
    token = request.cookies.get("access_token")
    if not token:
        header = request.headers.get("Authorization", "")
        if header.startswith("Bearer "):
            token = header[7:]
    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    try:
        payload = jwt.decode(token, _secret(), algorithms=[JWT_ALGORITHM])
        if payload.get("type") != "access":
            raise HTTPException(status_code=401, detail="Invalid token type")
        user = await db.users.find_one({"_id": ObjectId(payload["sub"])})
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        return user
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")


async def require_verified(user: dict = Depends(get_current_user)) -> dict:
    if not user.get("email_verified"):
        raise HTTPException(status_code=403, detail="Please verify your email to continue.")
    return user


async def require_admin(user: dict = Depends(get_current_user)) -> dict:
    if user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required.")
    return user


class RegisterInput(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginInput(BaseModel):
    email: EmailStr
    password: str


class EmailInput(BaseModel):
    email: EmailStr


class TokenInput(BaseModel):
    token: str


class ResetInput(BaseModel):
    token: str
    password: str = Field(min_length=8, max_length=128)


async def _create_verification(user_id: str, email: str, name: str):
    token = secrets.token_urlsafe(32)
    await db.email_tokens.insert_one({
        "token": token, "user_id": user_id, "type": "verify",
        "expires_at": datetime.now(timezone.utc) + timedelta(hours=24),
        "used": False,
    })
    await send_verification_email(email, name, f"{FRONTEND_URL}/verify-email?token={token}")


@router.post("/register")
async def register(input: RegisterInput, response: Response):
    email = input.email.lower().strip()
    if await db.users.find_one({"email": email}):
        raise HTTPException(status_code=400, detail="An account with this email already exists.")
    doc = {
        "name": input.name.strip(),
        "email": email,
        "password_hash": hash_password(input.password),
        "role": "user",
        "email_verified": False,
        "consent_accepted": False,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    result = await db.users.insert_one(doc)
    doc["_id"] = result.inserted_id
    await _create_verification(str(result.inserted_id), email, doc["name"])
    _set_cookies(response, create_access_token(str(result.inserted_id), email),
                 create_refresh_token(str(result.inserted_id)))
    return _public_user(doc)


@router.post("/login")
async def login(input: LoginInput, request: Request, response: Response):
    email = input.email.lower().strip()
    ip = request.client.host if request.client else "unknown"
    identifier = f"{ip}:{email}"
    attempt = await db.login_attempts.find_one({"identifier": identifier})
    if attempt and attempt.get("count", 0) >= 5:
        locked_until = attempt.get("locked_until")
        if locked_until and datetime.now(timezone.utc) < locked_until:
            raise HTTPException(status_code=429, detail="Too many attempts. Try again in 15 minutes.")
    user = await db.users.find_one({"email": email})
    if not user or not verify_password(input.password, user["password_hash"]):
        updated = await db.login_attempts.find_one_and_update(
            {"identifier": identifier},
            {"$inc": {"count": 1}},
            upsert=True,
            return_document=True,
        )
        if updated and updated.get("count", 0) >= 5:
            await db.login_attempts.update_one(
                {"identifier": identifier},
                {"$set": {"locked_until": datetime.now(timezone.utc) + timedelta(minutes=15)}},
            )
        raise HTTPException(status_code=401, detail="Invalid email or password.")
    await db.login_attempts.delete_one({"identifier": identifier})
    _set_cookies(response, create_access_token(str(user["_id"]), email),
                 create_refresh_token(str(user["_id"])))
    return _public_user(user)


@router.post("/logout")
async def logout(response: Response):
    response.delete_cookie("access_token", path="/")
    response.delete_cookie("refresh_token", path="/")
    return {"success": True}


@router.get("/me")
async def me(user: dict = Depends(get_current_user)):
    return _public_user(user)


@router.post("/refresh")
async def refresh(request: Request, response: Response):
    token = request.cookies.get("refresh_token")
    if not token:
        raise HTTPException(status_code=401, detail="No refresh token")
    try:
        payload = jwt.decode(token, _secret(), algorithms=[JWT_ALGORITHM])
        if payload.get("type") != "refresh":
            raise HTTPException(status_code=401, detail="Invalid token type")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    user = await db.users.find_one({"_id": ObjectId(payload["sub"])})
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    response.set_cookie("access_token", create_access_token(str(user["_id"]), user["email"]),
                        httponly=True, secure=True, samesite="none", max_age=1800, path="/")
    return _public_user(user)


@router.post("/verify-email")
async def verify_email(input: TokenInput):
    record = await db.email_tokens.find_one({"token": input.token, "type": "verify"})
    if not record or record.get("used") or record["expires_at"] < datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Verification link is invalid or expired.")
    await db.users.update_one({"_id": ObjectId(record["user_id"])}, {"$set": {"email_verified": True}})
    await db.email_tokens.update_one({"_id": record["_id"]}, {"$set": {"used": True}})
    return {"success": True}


@router.post("/resend-verification")
async def resend_verification(user: dict = Depends(get_current_user)):
    if user.get("email_verified"):
        return {"success": True, "message": "Already verified"}
    await _create_verification(str(user["_id"]), user["email"], user.get("name", ""))
    return {"success": True}


@router.post("/forgot-password")
async def forgot_password(input: EmailInput):
    user = await db.users.find_one({"email": input.email.lower().strip()})
    if user:
        token = secrets.token_urlsafe(32)
        await db.password_reset_tokens.insert_one({
            "token": token, "user_id": str(user["_id"]),
            "expires_at": datetime.now(timezone.utc) + timedelta(hours=1),
            "used": False,
        })
        await send_reset_email(user["email"], user.get("name", ""),
                               f"{FRONTEND_URL}/reset-password?token={token}")
    return {"success": True, "message": "If that email exists, a reset link has been sent."}


@router.post("/reset-password")
async def reset_password(input: ResetInput):
    record = await db.password_reset_tokens.find_one({"token": input.token})
    if not record or record.get("used") or record["expires_at"] < datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Reset link is invalid or expired.")
    await db.users.update_one({"_id": ObjectId(record["user_id"])},
                              {"$set": {"password_hash": hash_password(input.password)}})
    await db.password_reset_tokens.update_one({"_id": record["_id"]}, {"$set": {"used": True}})
    return {"success": True}


@router.post("/consent")
async def accept_consent(user: dict = Depends(get_current_user)):
    await db.users.update_one(
        {"_id": user["_id"]},
        {"$set": {"consent_accepted": True,
                  "consent_at": datetime.now(timezone.utc).isoformat()}},
    )
    updated = await db.users.find_one({"_id": user["_id"]})
    return _public_user(updated)


async def seed_admin():
    email = os.environ.get("ADMIN_EMAIL", "admin@jvscan.com")
    password = os.environ.get("ADMIN_PASSWORD", "admin123")
    existing = await db.users.find_one({"email": email})
    if existing is None:
        await db.users.insert_one({
            "name": "Admin", "email": email, "password_hash": hash_password(password),
            "role": "admin", "email_verified": True, "consent_accepted": True,
            "created_at": datetime.now(timezone.utc).isoformat(),
        })
    elif not verify_password(password, existing["password_hash"]):
        await db.users.update_one({"email": email},
                                  {"$set": {"password_hash": hash_password(password)}})
