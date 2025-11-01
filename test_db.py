from sqlalchemy import create_engine, text
from config import Config

def test_connection():
    try:
        # Create engine with the configured URI
        engine = create_engine(Config.SQLALCHEMY_DATABASE_URI)
        
        # Try to connect
        with engine.connect() as connection:
            print("Successfully connected to the database!")
            
            # Check current database
            result = connection.execute(text("SELECT DATABASE()"))
            current_db = result.scalar()
            print(f"Connected to database: {current_db}")
            
    except Exception as e:
        print("Connection failed!")
        print("Error:", str(e))

if __name__ == "__main__":
    test_connection()