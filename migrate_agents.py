import sqlite3

def migrate():
    try:
        conn = sqlite3.connect('test.db')
        cursor = conn.cursor()
        cursor.execute("ALTER TABLE agents ADD COLUMN memory_enabled BOOLEAN DEFAULT 0;")
        cursor.execute("ALTER TABLE agents ADD COLUMN status VARCHAR(50) DEFAULT 'active';")
        conn.commit()
        print("Migration successful: Added memory_enabled and status columns to agents table.")
    except Exception as e:
        print(f"Migration failed or already applied: {e}")
    finally:
        conn.close()

if __name__ == '__main__':
    migrate()
