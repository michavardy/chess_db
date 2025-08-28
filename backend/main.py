import logging
import os
from fastapi import FastAPI, HTTPException, Request, Response 
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from tinydb import TinyDB, Query
from datetime import datetime, timedelta
from typing import Optional, Callable
from cachetools import TTLCache
from backend.fastapi_objects import InvalidSessionTokenError, User, TokenInfo
from backend.tiny_client import TinyClient
from dotenv import load_dotenv
from base64 import b64decode
import hashlib
import bcrypt
import secrets
import asyncio


app = FastAPI()
RESULTS = TinyDB('backend/data/results.json')
USERS = TinyDB('backend/data/users.json')
QUERY = Query()
SESSION_TOKEN_CACHE = {}
tiny = TinyClient(RESULTS, USERS)
logger = logging.getLogger("uvicorn")
user_cache = TTLCache(maxsize=1000, ttl=3600)  # Cache with a TTL of 1 hour (3600 seconds)
load_dotenv()
SECRET_WORD_HASH = hashlib.sha256(os.environ.get("SECRET_WORD_SEED").encode()).hexdigest()
SESSION_TOKEN_MAX_ACTIONS = 5
SESSION_TOKEN_TIMEOUT = 600


##TODO
"""
user athentication mechanisms:
authentication, session token, datetime encryption, request_timer, rate_limit, action_limit, seed_time_limit, role_check, retire token after logout, messages that provide actions for frontend like reset token, step up token actions
users page: toggle validated, toggle trustable
results:
validated property, delete_all_unvalidated
frontend:
token timer
"""

# Add CORS middleware to your FastAPI app
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins, you can specify specific origins if needed
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods
    allow_headers=["*"],  # Allow only the Authorization header
    expose_headers=["*"]
)

def log_communication(func: Callable) -> Callable:
    async def wrapper(request: Request, response: Response):
        request_body = await request.body()
        logger.info(f"Request received: headers: {request.headers} body: {request_body}")
        return await func(request, response)
    return wrapper

def generate_session_token(user: User) -> str:
    global SESSION_TOKEN_CACHE
    token_bytes = secrets.token_bytes(32)  # Generate a random 32-byte token
    token = token_bytes.hex()  # Convert the token bytes to a hexadecimal string    return token
    SESSION_TOKEN_CACHE[token] = TokenInfo(user=user, created=datetime.now(), actions=0)
    return token
    
def handle_basic_auth(request: Request,  response: Response, credentials: str) -> Request:
    email, password = credentials.split(":")
    request.state.user = tiny.authenticate_user(email, password)
    if request.state.user:
        token = generate_session_token(request.state.user)
        response.headers['token'] = token
    return request, response

def handle_session_token(request: Request,  response: Response, credentials: str) -> Request:
    global SESSION_TOKEN_CACHE
    session_token = credentials
    request.state.reply['token'] = None
    request.state.user = SESSION_TOKEN_CACHE[session_token].user
    if SESSION_TOKEN_CACHE[session_token].actions < SESSION_TOKEN_MAX_ACTIONS:
        response.headers['token'] = session_token
    return request, response


def authenticate(func: Callable) -> Callable:
    async def wrapper(request: Request, response: Response):
        logger.info(f'authenticating user')
        authorization_header = request.headers.get("Authorization")
        authorization_scheme = authorization_header.split()[0]
        credentials = b64decode(authorization_header.split()[1]).decode("utf-8")
        if authorization_scheme == "basic":
            request, response = handle_basic_auth(request, response, credentials)
        elif authorization_scheme == "bearer":
            request, response = handle_session_token(request, response, credentials)
        else:
            request.state.user = None
        return await func(request, response)
    return wrapper        

@app.on_event("startup")
async def startup_event():
    # Start a background task to periodically clean up expired session tokens
    asyncio.create_task(delete_expired_tokens())

async def delete_expired_tokens() -> None:
    global SESSION_TOKEN_CACHE
    while True:
        await asyncio.sleep(60)  # Check for expired tokens every 60 seconds
        current_time = datetime.now()
        logger.debug(f'session token cache timeout check')
        if SESSION_TOKEN_CACHE:
            SESSION_TOKEN_CACHE = {token:SESSION_TOKEN_CACHE[token] for token in SESSION_TOKEN_CACHE.keys() if current_time - SESSION_TOKEN_CACHE[token].created < timedelta(SESSION_TOKEN_TIMEOUT)}


@app.get("/chess-db/secret")
async def give_secret():
    logger.debug(f'request secret dt hash')
    return {"DT_HASH":hashlib.sha256(str(datetime.now()).encode()).hexdigest()}


@app.get("/chess-db")
@log_communication
@authenticate
async def read_root(request: Request, response: Response):
    logger.info('test logger')
    response_body = {"testbody": "testbody1"}
    return response_body