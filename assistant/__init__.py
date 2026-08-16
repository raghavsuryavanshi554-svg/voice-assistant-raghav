"""A Hinglish voice assistant: sunta hai, kaam karta hai, jawab deta hai."""

from .app import Assistant
from .config import Config, load_dotenv

__all__ = ["Assistant", "Config", "load_dotenv"]
__version__ = "1.0.0"
