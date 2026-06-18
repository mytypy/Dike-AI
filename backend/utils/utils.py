from fastapi import Depends, Request, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from auth.auth_conf import UserAuth
from starlette import status
from db.models import QuestionType


security = HTTPBearer()


def re_type(stats: list):
    response = dict()
    
    for name, count in stats:
        response[name.value.capitalize()] = count
    
    return response


async def is_auth(request: Request, credentials: HTTPAuthorizationCredentials = Depends(security), auth: UserAuth = Depends(UserAuth)):
    access_token = credentials.credentials

    if access_token is None:
        raise HTTPException(detail='Вы не передали access token', status_code=status.HTTP_400_BAD_REQUEST)
    
    validate = await auth.decode_token(access_token, secret=auth.jwt_secret.ACCESS_TOKEN_SECRET)
    await auth.check_jti(request=request, user_id=int(validate.get('sub', -1)), jti=validate.get('jti', 'none'), type_jti='access')
    
    return validate


async def is_refresh_token(request: Request, auth: UserAuth = Depends(UserAuth)):
    cookies = request.cookies
    
    refresh_token = cookies.get('refresh_token')
    
    if not refresh_token:
        raise HTTPException(detail='Вы не передали RefreshToken!', status_code=status.HTTP_400_BAD_REQUEST)
    
    validate = await auth.decode_token(refresh_token, secret=auth.jwt_secret.REFRESH_SECRET)
    
    if validate.get("type") != "refresh":
        raise HTTPException(detail='Это не Refresh Token', status_code=status.HTTP_400_BAD_REQUEST)
    
    user_id = int(validate.get('sub', -1))
    jti = validate.get('jti', '')
    
    await auth.check_jti(request=request, user_id=user_id, jti=jti, type_jti='refresh')
    
    return validate


async def get_enum_name(name: str):
    return [i.name for i in QuestionType if i.value == name.upper()][0]