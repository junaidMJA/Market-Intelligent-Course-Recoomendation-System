from sqlalchemy import create_engine, inspect
import os
from dotenv import load_dotenv

env_path = os.path.join(os.path.dirname(__file__), '.env')
load_dotenv(env_path)
url = os.getenv("DATABASE_URL").strip('"').split("?")[0]

engine = create_engine(url)
inspector = inspect(engine)
print("Tables in DB:")
for table_name in inspector.get_table_names():
    print(f"- {table_name}")
