import os
MIMO_API_KEY = os.getenv("MIMO_API_KEY", "")
MIMO_BASE_URL = os.getenv("MIMO_BASE_URL", "https://api.xiaomimimo.com/v1")
MODEL_DEFAULT = "mimo-v2.5"
MODEL_DEEP = "mimo-v2.5pro"
DB_PATH = os.getenv("CHAINCOMPLIANCE_DB", "chaincompliance.db")
