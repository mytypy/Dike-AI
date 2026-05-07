import logging
import redis.asyncio as aioredis
from fastapi import Depends, Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.exceptions import HTTPException
from auth.auth_conf import UserAuth


security = HTTPBearer()


def re_type(stats: list):
    response = dict()
    
    for name, count in stats:
        response[name.value.capitalize()] = count
    
    return response


async def is_auth(request: Request, credentials: HTTPAuthorizationCredentials = Depends(security), auth = Depends(UserAuth)):
    access_token = credentials.credentials

    if access_token is None:
        raise HTTPException(detail='Вы не передали access token', status_code=403)
    
    validate = await auth.decode_token(access_token, secret=auth.jwt_secret.SECRET)
    
    return validate


async def is_refresh_token(request: Request, auth = Depends(UserAuth)):
    cookies = request.cookies
    
    refresh_token = cookies.get('refresh_token')
    
    if not refresh_token:
        raise HTTPException(detail='Вы не передали RefreshToken!', status_code=403)
    
    validate = await auth.decode_token(refresh_token, secret=auth.jwt_secret.REFRESH_SECRET)
    
    if validate.get("type") != "refresh":
        raise HTTPException(detail='Это не Refresh Token', status_code=403)
    
    user_id = int(validate.get('sub', -1))
    jti = validate.get('jti', '')
    
    await check_jti(request=request, user_id=user_id, jti=jti)
    
    return validate


async def get_tokens(request: Request, user_id: int, auth: UserAuth):
    expire_access_minutes = auth.jwt_secret.ACCESS_TOKEN_EXPIRE_MINUTES
    expire_refresh_minutes = auth.jwt_secret.REFRESH_TOKEN_EXPIRE_MINUTES
    
    access_token = await auth.create_acess_token(user_id=user_id, expire_minutes=expire_access_minutes)
    jti, refresh_token = await auth.create_refresh_token(user_id=user_id, expire_minutes=expire_refresh_minutes)
    await set_jti(request=request, user_id=user_id, jti=jti, time_expire=expire_refresh_minutes * 60)
    
    response = JSONResponse(content={'accessToken': access_token})
    response.set_cookie(
        "refresh_token",
        refresh_token,
        httponly=True,
        secure=True,
        samesite="lax",
        path="/",
        max_age=expire_refresh_minutes * 60
    )
    
    return response 


async def check_jti(request: Request, user_id: int, jti: str):
    redis: aioredis.Redis = request.app.state.redis
    
    key = f'{user_id}_jti'
    
    redis_jti = await redis.get(key)
    
    if redis_jti != jti and redis_jti is not None:
        raise HTTPException(detail='Это не актуальный Refresh Token', status_code=403)


async def set_jti(request: Request, user_id: int, jti: str, time_expire: int):
    redis: aioredis.Redis = request.app.state.redis
    key = f'{user_id}_jti'
    
    await redis.delete(key)
    await redis.set(key, jti)
    await redis.expire(name=key, time=time_expire)