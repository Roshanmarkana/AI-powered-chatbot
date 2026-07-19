import os
from dotenv import load_dotenv


BASE_DIR = os.path.dirname(os.path.abspath(__file__))

env_path = os.path.join(BASE_DIR, ".env")

print("Loading env from:", env_path)
print("Exists:", os.path.exists(env_path))


load_dotenv(dotenv_path=env_path)


DATABASE_URL = os.getenv("DATABASE_URL")

GROOQ_API_KEY = os.getenv("GROOQ_API_KEY")


print("DATABASE_URL:", DATABASE_URL)
print("GROOQ_API_KEY:", "Loaded" if GROOQ_API_KEY else None)


if not DATABASE_URL:
    raise ValueError("GROOQ_URL is not set in .env")


if not GROOQ_API_KEY:
    raise ValueError("GROOQ_API_KEY is not set in .env")