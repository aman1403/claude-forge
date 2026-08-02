"""Environment variable loading.

Loads from .env file and exposes database + API configuration.
Domain-specific config (system prompts, etc.) belongs in your app, not here.
"""

import os
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

# PostgreSQL connection
RDS_HOST = os.getenv("RDS_HOST", "localhost")
RDS_PORT = int(os.getenv("RDS_PORT", "5432"))
RDS_DATABASE = os.getenv("RDS_DATABASE", "postgres")
RDS_USERNAME = os.getenv("RDS_USERNAME", "")
RDS_PASSWORD = os.getenv("RDS_PASSWORD", "")
