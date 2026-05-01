from typing import Any
from fastapi import HTTPException
from urllib.parse import unquote
from datetime import timedelta, datetime, timezone
from models.settings import JWTSecret, BotSecret

import json
import uuid
import hmac
import hashlib
import jwt
    
    
class UserAuth:
    
    def __init__(self):
        self.jwt_secret = JWTSecret()
        self.bot_secret = BotSecret()
        
    async def create_acess_token(self, user_id: int, expire_minutes: int = 10):
        expire = datetime.now(timezone.utc) + timedelta(minutes=expire_minutes)
        
        payload = {
            "sub": str(user_id),
            "type": "access",
            "exp": expire
            }
        
        return jwt.encode(payload=payload, key=self.jwt_secret.SECRET, algorithm=self.jwt_secret.ALGORITHM)
    
    async def create_refresh_token(self, user_id: int, expire_minutes: int = 3600):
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
            key=self.jwt_secret.REFRESH_SECRET,
            algorithm=self.jwt_secret.ALGORITHM
        )

        return jti, token
    
    async def decode_token(self, token: str, secret: str) -> dict[str, Any]:
        try:
            token = jwt.decode(jwt=token, key=secret, algorithms=self.jwt_secret.ALGORITHM)
        except jwt.ExpiredSignatureError:
            raise HTTPException(403, 'Токен истек')
        except jwt.InvalidTokenError:
            raise HTTPException(403, 'Токен инвалид')
        
        return token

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
        
        raise HTTPException(detail={'response': 'Telegram Access denied'}, status_code=403)