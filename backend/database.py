from langchain_community.utilities import SQLDatabase
from config import DATABASE_URL

db = SQLDatabase.from_uri(
    DATABASE_URL,
    schema="public",
    view_support=True
)