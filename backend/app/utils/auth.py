from jose import JWTError, jwt
from datetime import datetime, timedelta
from passlib.context import CryptContext

# Secret key and algorithm settings
SECRET_KEY = "secret123"  # Use env variable in production
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 500

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Create JWT token
def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

# Decode and verify JWT token
def verify_token(token: str | None):
    if token is None:
        return None
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload.get("sub")
    except JWTError:
        return None
# Hash user password
def hash_password(password: str) -> str:
    return pwd_context.hash(password)

# Verify user password
def verify_password(plain_password:
     str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

