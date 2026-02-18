import os
import sqlite3
import pymysql
from dotenv import load_dotenv

load_dotenv()

def migrate():
    url = os.getenv("DATABASE_URL") or os.getenv("URL_DO_BANCO_DE_DADOS")
    if not url:
        url = "sqlite:///./v42_database.db"
    
    print(f"Migrating database: {url}")
    
    if url.startswith("sqlite:///"):
        path = url.replace("sqlite:///", "")
        conn = sqlite3.connect(path)
        cursor = conn.cursor()
        try:
            cursor.execute("ALTER TABLE analyses ADD COLUMN details_json VARCHAR(4000)")
            conn.commit()
            print("Successfully added details_json to SQLite")
        except sqlite3.OperationalError as e:
            if "duplicate column name" in str(e).lower():
                print("Column details_json already exists.")
            else:
                print(f"Error: {e}")
        finally:
            conn.close()
    
    elif "mysql" in url or "tidb" in url:
        # Simple parser for mysql url
        # mysql+pymysql://user:pass@host:port/db?params
        db_url = url.replace("mysql+pymysql://", "").replace("mysql://", "")
        import re
        # Match user, password, host, port, and database (up to ?)
        match = re.search(r'([^:]+):([^@]+)@([^:/]+):?(\d+)?/([^?]+)', db_url)
        if match:
            user, password, host, port, database = match.groups()
            port = int(port) if port else 3306 
            
            conn = pymysql.connect(
                host=host,
                port=port,
                user=user,
                password=password,
                database=database,
                ssl={"ssl_mode": "PREFERRED"}
            )
            cursor = conn.cursor()
            try:
                cursor.execute("ALTER TABLE analyses ADD COLUMN details_json VARCHAR(4000)")
                conn.commit()
                print("Successfully added details_json to MySQL/TiDB")
            except Exception as e:
                if "Duplicate column name" in str(e):
                    print("Column details_json already exists.")
                else:
                    print(f"Error: {e}")
            finally:
                conn.close()

if __name__ == "__main__":
    migrate()
