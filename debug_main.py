import os
import psycopg2
from dotenv import load_dotenv

print("=" * 70)
print("DATABASE CONNECTION DEBUG TOOL")
print("=" * 70)

# Load environment variables
print("\n1. Loading .env file...")
load_dotenv()

# Check if .env values are loaded
print("\n2. Environment Variables Check:")
print("-" * 70)
db_host = os.getenv('DB_HOST')
db_port = os.getenv('DB_PORT')
db_user = os.getenv('DB_USER')
db_password = os.getenv('DB_PASSWORD')
db_name = os.getenv('DB_NAME')
api_key = os.getenv('GEMINI_API_KEY')

print(f"DB_HOST: {db_host if db_host else '❌ NOT FOUND'}")
print(f"DB_PORT: {db_port if db_port else '❌ NOT FOUND'}")
print(f"DB_USER: {db_user if db_user else '❌ NOT FOUND'}")
print(f"DB_PASSWORD: {'✅ SET' if db_password else '❌ NOT FOUND'}")
print(f"DB_NAME: {db_name if db_name else '❌ NOT FOUND'}")
print(f"GEMINI_API_KEY: {'✅ SET' if api_key else '❌ NOT FOUND'}")

# Check if .env file exists
print("\n3. Checking .env file location:")
print("-" * 70)
env_path = os.path.join(os.getcwd(), '.env')
if os.path.exists(env_path):
    print(f"✅ .env file found at: {env_path}")
else:
    print(f"❌ .env file NOT found at: {env_path}")
    print("Please create .env file in the same directory as this script")

# Try to connect to PostgreSQL
print("\n4. Testing Database Connection:")
print("-" * 70)

if not all([db_host, db_port, db_user, db_password, db_name]):
    print("❌ Cannot connect - missing environment variables")
else:
    try:
        # Connection config
        db_config = {
            'host': db_host,
            'port': int(db_port),
            'user': db_user,
            'password': db_password,
            'dbname': db_name
        }
        
        print(f"Attempting to connect with:")
        print(f"  Host: {db_config['host']}")
        print(f"  Port: {db_config['port']}")
        print(f"  User: {db_config['user']}")
        print(f"  Database: {db_config['dbname']}")
        print()
        
        # Connect
        conn = psycopg2.connect(**db_config)
        cursor = conn.cursor()
        
        # Check current database
        cursor.execute("SELECT current_database();")
        current_db = cursor.fetchone()[0]
        print(f"✅ Connected successfully!")
        print(f"✅ Current database: {current_db}")
        
        if current_db != db_name:
            print(f"⚠️  WARNING: Connected to '{current_db}' but expected '{db_name}'")
        
        # Check for tables
        print("\n5. Checking Tables in Database:")
        print("-" * 70)
        cursor.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public' AND table_type = 'BASE TABLE'
            ORDER BY table_name;
        """)
        tables = cursor.fetchall()
        
        if tables:
            print(f"✅ Found {len(tables)} table(s):")
            for (table_name,) in tables:
                print(f"  - {table_name}")
                
                # Count rows in each table
                try:
                    cursor.execute(f"SELECT COUNT(*) FROM {table_name};")
                    count = cursor.fetchone()[0]
                    print(f"    → {count} rows")
                except Exception as e:
                    print(f"    → Error counting: {e}")
        else:
            print("❌ No tables found in database!")
            print("This is why you're getting 'relation does not exist' error")
        
        # Check specifically for employees table
        print("\n6. Checking 'employees' Table:")
        print("-" * 70)
        cursor.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_name = 'employees'
            );
        """)
        employees_exists = cursor.fetchone()[0]
        
        if employees_exists:
            print("✅ 'employees' table EXISTS")
            
            # Get column info
            cursor.execute("""
                SELECT column_name, data_type 
                FROM information_schema.columns 
                WHERE table_name = 'employees' AND table_schema = 'public'
                ORDER BY ordinal_position;
            """)
            columns = cursor.fetchall()
            print("\nColumns:")
            for col_name, col_type in columns:
                print(f"  - {col_name} ({col_type})")
            
            # Try to select from it
            print("\nTrying SELECT * FROM employees LIMIT 3:")
            cursor.execute("SELECT * FROM employees LIMIT 3;")
            rows = cursor.fetchall()
            print(f"✅ Successfully retrieved {len(rows)} rows")
            
        else:
            print("❌ 'employees' table DOES NOT EXIST")
            print("\nPossible reasons:")
            print("  1. You're connected to wrong database")
            print("  2. Table was created in different schema")
            print("  3. Table hasn't been created yet")
        
        cursor.close()
        conn.close()
        
    except psycopg2.Error as e:
        print(f"❌ Database connection failed!")
        print(f"Error: {e}")
        print("\nPossible issues:")
        print("  1. PostgreSQL server is not running")
        print("  2. Wrong credentials in .env file")
        print("  3. Database doesn't exist")
        print("  4. User doesn't have permission")
    
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

print("\n" + "=" * 70)
print("DEBUG COMPLETE")
print("=" * 70)
print("\nIf all checks passed but your script still fails,")
print("the issue is in how your main script handles the connection.")
print("\nNext steps:")
print("  1. If .env not found → Create it in same directory as script")
print("  2. If tables not found → You're connected to wrong database")
print("  3. If connection fails → Check PostgreSQL is running")
print("=" * 70)