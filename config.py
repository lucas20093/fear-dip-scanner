"""
Central config loader.
Reads API keys from the .env file so no secret is ever hardcoded.
Import `cfg` anywhere you need a key: from config import cfg
"""

import os
from dotenv import load_dotenv

load_dotenv()  # reads .env from the project root into os.environ

class _Config:
    ALPACA_API_KEY: str = os.getenv("ALPACA_API_KEY", "")
    ALPACA_SECRET_KEY: str = os.getenv("ALPACA_SECRET_KEY", "")
    FMP_API_KEY: str = os.getenv("FMP_API_KEY", "")
    ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")

cfg = _Config()
