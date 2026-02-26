from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# 1. The URL to find our Postgres container
# Format: postgresql://[user]:[password]@[service_name]:[port]/[db_name]
DATABASE_URL = "postgresql://user:password@db:5432/logs_db"

# 2. Create the 'Engine' (The Pipe)
engine = create_engine(DATABASE_URL)

# 3. Create a 'Session' factory (How we talk to the DB)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 4. The 'Base' class (The blueprint for our tables)
Base = declarative_base()

# 5. Define our 'Logs' Table
class LogEntry(Base):
    __tablename__ = "logs"

    id = Column(Integer, primary_key=True, index=True)
    message = Column(String)