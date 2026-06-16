from typing import Any, Literal
from fastapi import HTTPException, status, Request
from fastapi.responses import JSONResponse
from urllib.parse import unquote
from datetime import timedelta, datetime, timezone
from models.settings import JWTSecret, BotSecret
import redis.asyncio as aioredis

import json
import uuid
import hmac
import hashlib
import jwt
    
    
class UserAuth:
    
    def __init__(self):
        self.jwt_secret = JWTSecret()
        self.bot_secret = BotSecret()
        
    async def create_acess_token(self, user_id: int, expire_minutes: int = 10) -> tuple[str, str]:
        expire = datetime.now(timezone.utc) + timedelta(minutes=expire_minutes)
        jti = str(uuid.uuid4())
        
        payload = {
            "sub": str(user_id),
            "type": "access",
            "jti": jti,
            "exp": expire
            }
        token = jwt.encode(payload=payload, key=self.jwt_secret.ACCESS_TOKEN_SECRET, algorithm=self.jwt_secret.ALGORITHM)
        
        return jti, token
    
    async def create_refresh_token(self, user_id: int, expire_minutes: int = 3600) -> tuple[str, str]:
        now = datetime.now(timezone.utc)
        expire = now + timedelta(minutes=expire_minutes)

        jti = str(uuid.uuid4())

        payload = {
            "sub": str(user_id),
            "type": "refresh",
            "exp": expire,
            "jti": jti,
            "iat": now,
        }

        token = jwt.encode(
            payload=payload,
            key=self.jwt_secret.REFRESH_TOKEN_SECRET,
            algorithm=self.jwt_secret.ALGORITHM
        )

        return jti, token
    
    async def decode_token(self, token: str, secret: str) -> dict[str, Any]:
        try:
            token = jwt.decode(jwt=token, key=secret, algorithms=self.jwt_secret.ALGORITHM)
        except jwt.ExpiredSignatureError:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Токен истек')
        except jwt.InvalidTokenError:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Токен инвалид')
        
        return token

    async def get_tokens(self, request: Request, user_id: int):
        expire_access_minutes = self.jwt_secret.ACCESS_TOKEN_EXPIRE_MINUTES
        expire_refresh_minutes = self.jwt_secret.REFRESH_TOKEN_EXPIRE_MINUTES
        
        jti_access, access_token = await self.create_acess_token(user_id=user_id, expire_minutes=expire_access_minutes)
        jti_refresh, refresh_token = await self.create_refresh_token(user_id=user_id, expire_minutes=expire_refresh_minutes)
        
        await self.set_jti(request=request, user_id=user_id, jti=jti_access, time_expire=expire_access_minutes * 60, type_jti='access')
        await self.set_jti(request=request, user_id=user_id, jti=jti_refresh, time_expire=expire_refresh_minutes * 60, type_jti='refresh')
        
        response = JSONResponse(content={'accessToken': access_token})
        response.set_cookie(
            "refresh_token",
            refresh_token,
            httponly=True,
            secure=True,
            samesite="none",
            path="/",
            max_age=expire_refresh_minutes * 60
        )
        
        return response 

    async def check_jti(self, request: Request, user_id: int, jti: str, type_jti: Literal['access', 'refresh']):
        redis: aioredis.Redis = request.app.state.redis
        
        key = f'{user_id}_{type_jti}_jti'
        
        redis_jti = await redis.get(key)
        
        if redis_jti != jti and redis_jti is not None:
            raise HTTPException(detail=f'Это не актуальный {type_jti.title()} Token', status_code=status.HTTP_403_FORBIDDEN)

    async def set_jti(self, request: Request, user_id: int, jti: str, time_expire: int, type_jti: Literal['access', 'refresh']):
        redis: aioredis.Redis = request.app.state.redis
        key = f'{user_id}_{type_jti}_jti'
        
        await redis.delete(key)
        await redis.set(key, jti)
        await redis.expire(name=key, time=time_expire)

    async def telegram_validate(self, init_data: dict) -> dict | str:
        init_data = init_data['initData']
        
        vals = {k: unquote(v) for k, v in [s.split('=', 1) for s in init_data.split('&')]}
        user = json.loads(vals['user']) # Сам юзер
        user_id = user['id']
        
        data_check_string = '\n'.join(f"{k}={v}" for k, v in sorted(vals.items()) if k != 'hash')

        secret_key = hmac.new("WebAppData".encode(), self.bot_secret.TOKEN.encode(), hashlib.sha256).digest()
        
        h = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256)

        if h.hexdigest() == vals['hash']:   
            return user_id
        
        raise HTTPException(detail={'response': 'Telegram Access denied'}, status_code=status.HTTP_403_FORBIDDEN)