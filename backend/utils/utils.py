from fastapi import Depends, Request, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.exceptions import HTTPException
from auth.auth_conf import UserAuth


security = HTTPBearer()


async def is_auth(request: Request, credentials: HTTPAuthorizationCredentials = Depends(security), auth = Depends(UserAuth)):
    access_token = credentials.credentials

    if access_token is None:
        raise HTTPException(detail='Вы не передали access token', status_code=403)
    
    validate = await auth.decode_token(access_token)
    
    if isinstance(validate, str):
        raise HTTPException(detail=validate, status_code=403)
    
    return validate