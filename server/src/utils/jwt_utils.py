import os
from datetime import datetime, timedelta

from dotenv import load_dotenv
from fastapi import HTTPException, status
from jose import jwt, JWTError

from src.schemas.schemas import TokenUserPayload

load_dotenv()

TOKEN_SECRET_KEY = os.getenv("TOKEN_SECRET_KEY")
TOKEN_ALGORITHM = os.getenv("TOKEN_ALGORITHM")
TOKEN_EXPIRE_MINUTES = float(os.getenv("TOKEN_EXPIRE_MINUTES"))


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """
    Creates a JWT access token with expiration time, designed to accept a user dictionary.

    If 'user_id' is present in the data, it is automatically mapped to the
    standard JWT 'sub' (subject) claim.
    """
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire})

    # Check for 'user_id' and map it to 'sub' for JWT standard compliance
    if 'user_id' in to_encode:
        # JWT sub claim must be a string, so convert BigInt/int user_id
        to_encode['sub'] = str(to_encode.pop('user_id'))

    if 'sub' not in to_encode:
        # Must still enforce a subject for authentication purposes
        raise ValueError("JWT data must contain a 'sub' field or a 'user_id' field.")

    encoded_jwt = jwt.encode(to_encode, TOKEN_SECRET_KEY, algorithm=TOKEN_ALGORITHM)
    return encoded_jwt


def decode_access_token(token: str) -> TokenUserPayload:
    """
    Decodes and validates a JWT access token.

    Raises HTTPException 401 on failure (expired, invalid signature, or invalid structure).

    Returns:
        TokenUserPayload: The validated user payload object.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        # 1. Decode the token: verifies signature and expiration (exp claim)
        payload = jwt.decode(token, TOKEN_SECRET_KEY, algorithms=[TOKEN_ALGORITHM])

        # 2. Extract and validate the subject ('sub' corresponds to user_id)
        # Note: 'sub' comes out as a string, but the Pydantic model expects an int 'user_id'
        user_id_str: str = payload.get("sub")
        if user_id_str is None:
            raise credentials_exception

        # 3. Transform the payload back into the expected Pydantic model structure
        # We need to map 'sub' (str) back to 'user_id' (int) for the Pydantic model
        payload['user_id'] = user_id_str
        # Remove the 'sub' claim as it's not in our Pydantic model
        payload.pop('sub', None)

        # The 'exp' field is also a JWT standard field and not in TokenUserPayload
        payload.pop('exp', None)

        # 4. Validate payload against the TokenUserPayload schema
        return TokenUserPayload.model_validate(payload)
    except JWTError:
        # This catches errors like signature verification failure or token expiration
        raise credentials_exception
    except ValueError:
        # This catches errors during int conversion (e.g., if 'sub' wasn't numeric)
        raise credentials_exception
    except Exception:
        # Catch any other unexpected validation or Pydantic errors
        raise credentials_exception
