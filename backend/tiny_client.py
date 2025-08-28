import logging
import uuid
from datetime import datetime
from typing import  Any, Optional
from tinydb import TinyDB, Query
from fastapi import HTTPException
from backend.fastapi_objects import InvalidSessionTokenError, TinyValidationError, TinyAuthorizationError, Result, User
from pydantic import ValidationError
import bcrypt

#RESULTS = TinyDB('data/results.json')
#USERS = TinyDB('data/users.json')
#QUERY = Query()

logger = logging.getLogger("uvicorn")

class TinyClient():
    
    def __init__(self, results: TinyDB, users: TinyDB) -> None:
        self.RESULTS = results 
        self.USERS = users
    
    def get_user(self, username:str) -> User:
        logger.info("gettng user data for user: {username}")
        user = self.USERS.get(Query().username == username)
        if user:
            return User(**user)
        else:
            raise HTTPException(status_code=404, detail="User not found")

    def authenticate_user(self, email: str, password: str) -> User:
        logger.info(f"Authorizing user with email: {email}")
        # Search for the user in the database using the email
        user_data = self.USERS.get(Query().email == email)
        if user_data:
            # Check if the provided password matches the hashed password stored in the database
            hashed_password = user_data.get('password')
            if bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8')):
                # If the password matches, return the User object
                return User(**user_data)
            else:
                raise TinyAuthorizationError("incorrect password")
        else:
            raise TinyAuthorizationError("user not found")


    def get_result(self, result_id) -> Result:
        logger.info('geting result: {result_id}')
        result = self.RESULTS.get(QUERY().id == result_id)
        if result:
            return Result(**result)
        else:
            raise HTTPException(status_code=404, detail="Result not found")
        

    def get_all_users(self) -> list[User]:
        logger.info(f'getting all users')
        return [User(**user) for user in self.USERS.all()]


    def get_all_results(self):
        pass

    def remove_user(self, user_id):
        pass

    def remove_result(self, result_id):
        pass
    
    def remove_all_users(self) -> None:
        logger.info(f'removing all users from db')
        self.USERS.truncate()


    def remove_all_results(self):
        pass

    def modify_user(self, username:str, attributes: dict):
        logger.info(f'modify user: {username} to: {attributes}')
        user = self.USERS.get(Query().username == username)
        if not user:
            raise TinyValidationError(f"User with username '{username}' not found")

        # Update the user's attributes
        updated_user = {**user, **attributes}

        # Validate the updated user
        self.validate_new_user(User(**updated_user), modified=True)

        # Update the user's record in the database
        self.USERS.update(updated_user, Query().username == username)

        logger.info("User modified successfully.")



    def modify_result(self, result_id, new_result):
        pass
    

    def validate_new_user(self, user:User, modified=False) -> None:
        # check that user is valid User Object
        User(**user.dict())
        # check that username is unique
        if not modified:
            userNotUnique = bool(self.USERS.get(QUERY.username == user.username))
            if userNotUnique:
                raise TinyValidationError(f"username: {user.username} is not unique")
        # check that there is only one admin
        adminUserExists = bool(self.USERS.get(QUERY.isAdmin == True))
        if (user.isAdmin == True) and adminUserExists:
            raise TinyValidationError(f'current user is not authorized to be admin')
        return True

    def add_user(self, user:User) -> None:
        logger.info(f'adding user: {user}')
        self.validate_new_user(user)
        # If validation is successful, insert the user into the database
        self.USERS.insert(user.dict())
        logger.info("User added successfully.")

    
    def add_result(self, result:Result) -> None:
        logger.info(f'adding new result: {result}')
        try:
            # Validate the user object
            result = Result(**result.dict())
            # If validation is successful, insert the user into the database
            self.RESULTS.insert(result.dict())
            logger.info("result added successfully.")
        except ValidationError as e:
            logger.error(f"Invalid result object: {e}")

# Function to hash a password with a salt
def hash_password(password: str) -> str:
    salt = bcrypt.gensalt()
    hashed_password = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed_password.decode('utf-8')

# Function to verify a password against its hash
def verify_password(password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))

if __name__ == "__main__":

    tiny = TinyClient(RESULTS, USERS)
    
    micha_user = User(
        id= str(uuid.uuid4()),
        created= str(datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")),
        username= "micha",
        email= "micha.vardy@tufin.com",
        password= hash_password('123456'),
        validated= True,
        isTrustable= True,
        isAdmin= True,
        elo= 400
    )
    john_user = User(
        id= str(uuid.uuid4()),
        created= str(datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")),
        username= "john",
        email= "john.doe@tufin.com",
        password= hash_password('123456'),
        validated= True,
        isTrustable= True,
        isAdmin= False,
        elo= 400
    )

    tiny.remove_all_users()
    tiny.add_user(micha_user)
    tiny.add_user(john_user)
    users = tiny.get_all_users()
    print(users)
    print(tiny.get_user("micha"))
    tiny.modify_user("john", {"isTrustable":False})
    print(tiny.get_user("john"))