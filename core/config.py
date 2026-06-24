import os
from dotenv import load_dotenv

load_dotenv()

# Exotel credentials
EXOTEL_API_KEY    = os.getenv("EXOTEL_API_KEY", "")
EXOTEL_API_SECRET = os.getenv("EXOTEL_API_SECRET", "")
EXOTEL_ACCOUNT_SID = os.getenv("EXOTEL_ACCOUNT_SID", "")
# App settings
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
LOG_LEVEL   = os.getenv("LOG_LEVEL", "INFO")


NGROK_URL         = os.getenv("NGROK_URL", "")
SARVAM_API_KEY = os.getenv("SARVAM_API_KEY", "")