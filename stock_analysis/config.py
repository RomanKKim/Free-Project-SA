from pathlib import Path

# Base path for the project
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "stocks.db"

# Ensure the data directory exists when the module is imported
DATA_DIR.mkdir(parents=True, exist_ok=True)
