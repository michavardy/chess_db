from pydantic import BaseModel
from typing import Union, Literal, Callable, Any, Optional
from fastapi import HTTPException
from pydantic import ValidationError
from datetime import datetime

class InvalidSessionTokenError(HTTPException):
    def __init__(self):
        detail = "Invalid session token"
        super().__init__(status_code=401, detail=detail)

class TinyValidationError(Exception):
    def __init__(self, message="Validation error occurred", errors=None):
        super().__init__(message)
        self.errors = errors or []

    def __str__(self):
        return f"{self.__class__.__name__}: {self.message}"
    
class TinyAuthorizationError(Exception):
    def __init__(self, message="Authorization error occurred", errors=None):
        super().__init__(message)
        self.errors = errors or []

    def __str__(self):
        return f"{self.__class__.__name__}: {self.message}"



class Result(BaseModel):
    id: str
    time_control: str
    created: str
    player_white: str
    player_black: str
    result: str

class User(BaseModel):
    id: str
    created: str
    username: str
    email: str
    password: str
    validated: bool
    isTrustable: bool
    isAdmin: bool
    elo: float

class TokenInfo(BaseModel):
    user: User
    created: datetime = datetime.now()
    actions: int = 0
