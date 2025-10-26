import os
from loguru import logger

LOG_DIR = os.path.join(os.path.dirname(__file__), "logs")
os.makedirs(LOG_DIR, exist_ok=True)
logger.add(os.path.join(LOG_DIR, "app.log"), rotation="10 MB", retention="10 days")
