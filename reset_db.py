import pymysql
from config import Config

def reset_database():
    # Extract database name from URI
    uri = Config.SQLALCHEMY_DATABASE_URI
    user = uri.split('://')[1].split(':')[0]
    password = uri.split(':')[2].split('@')[0]
    host = uri.split('@')[1].split('/')[0]
    database = uri.split('/')[-1]
    
    try:
        # Connect without database first
        conn = pymysql.connect(
            host=host,
            user=user,
            password=password
        )
        
        with conn.cursor() as cursor:
            print(f"Dropping database {database} if exists...")
            cursor.execute(f"DROP DATABASE IF EXISTS {database}")
            print(f"Creating database {database}...")
            cursor.execute(f"CREATE DATABASE {database}")
            print("Database reset successfully!")
            
    except Exception as e:
        print(f"Error resetting database: {str(e)}")
    finally:
        conn.close()

if __name__ == "__main__":
    reset_database()