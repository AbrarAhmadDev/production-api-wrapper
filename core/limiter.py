from slowapi import Limiter
from slowapi.util import get_remote_address

from core.config import RATE_LIMIT # type: ignore


limiter = Limiter(
    key_func=get_remote_address,
)