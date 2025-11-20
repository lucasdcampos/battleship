import logging

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, SecurityScopes
from jose import JWTError, ExpiredSignatureError

from src.schemas.schemas import TokenUserPayload
from src.utils.jwt_utils import decode_access_token

logger = logging.getLogger(__name__)

# Define the OAuth2 scheme, pointing to the login endpoint
# This tells FastAPI to look for a 'Bearer' token in the Authorization header
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="users/login/")


async def get_current_user(
    security_scopes: SecurityScopes,
    token: str = Depends(oauth2_scheme),  # Extracts the token string from the header
) -> TokenUserPayload:
    """
    Dependency that extracts, validates, and decodes the JWT token.
    Raises HTTPException 401 if the token is missing, expired, or invalid.

    Returns the validated TokenUserPayload object.
    """
    # The decode_access_token function handles signature verification,
    # expiration check, and data validation (mapping 'sub' to 'user_id').
    try:
        logger.info(f"Bearer token: {token}")

        user_data = decode_access_token(token)

        logger.info(f"User {user_data.username} successfully validated")

        # If the user data is successfully decoded, return the Pydantic model
        return user_data

    except ExpiredSignatureError:
        logger.warning("Token provided is expired.")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except JWTError:
        logger.warning("Token signature is invalid or token structure is malformed.")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except Exception as e:
        logger.error(f"Unexpected error during token decoding: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials.",
            headers={"WWW-Authenticate": "Bearer"},
        )
