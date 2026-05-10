import os
import time
import datetime
from datetime import timezone
import psycopg2
from psycopg2 import pool, extras
from typing import Generator
from skill_graph.persistence import init_skill_graph_tables

# Configuration
DATABASE_URL = os.getenv("DATABASE_URL")

# Railway/Postgres fix: replace postgres:// with postgresql:// if needed
if DATABASE_URL and DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

if not DATABASE_URL:
    print("WARNING: DATABASE_URL is not set. Defaulting to local postgres.")
    DATABASE_URL = "postgresql://localhost/datasciencetutor"

# Connection Pool initialization with retry logic
connection_pool = None
def initialize_pool():
    global connection_pool
    if connection_pool is not None:
        return True
        
    max_retries = 3
    for i in range(max_retries):
        try:
            params = {"dsn": DATABASE_URL}
            # Only enforce SSL for truly external (non-local, non-internal) connections
            if all(x not in DATABASE_URL for x in ["localhost", "127.0.0.1", ".internal"]):
                if "sslmode" not in DATABASE_URL:
                    params["sslmode"] = "require"
            
            connection_pool = psycopg2.pool.ThreadedConnectionPool(1, 20, **params)
            print("INFO: PostgreSQL Threaded Connection Pool initialized.")
            return True
        except Exception as e:
            print(f"WARNING: Pool initialization attempt {i+1} failed: {e}")
            if i < max_retries - 1:
                time.sleep(2)
            else:
                print(f"CRITICAL: Failed to initialize PostgreSQL pool after {max_retries} attempts.")
                return False

def get_db_conn():
    """Generator for database connections from the pool."""
    global connection_pool
    if connection_pool is None:
        if not initialize_pool():
            raise Exception("Database connection pool is not initialized.")
    
    conn = connection_pool.getconn()
    try:
        if conn.closed != 0:
            connection_pool.putconn(conn, close=True)
            conn = connection_pool.getconn()
        
        yield conn
    except Exception:
        if conn:
            connection_pool.putconn(conn, close=True)
            conn = None
        raise
    finally:
        if conn and conn.closed == 0:
            connection_pool.putconn(conn)

def init_db():
    """Initializes the database schema using raw SQL."""
    global connection_pool
    if connection_pool is None:
        if not initialize_pool():
            return

    conn = connection_pool.getconn()
    conn.autocommit = True
    try:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    email VARCHAR(255) UNIQUE NOT NULL,
                    hashed_password TEXT,
                    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
                    current_task_id TEXT DEFAULT 'basic-exploration',
                    current_step_index INTEGER DEFAULT 0,
                    completed_tasks JSONB DEFAULT '[]'::jsonb,
                    ai_impressions TEXT DEFAULT 'Yeni bir öğrenci.',
                    performance_history JSONB DEFAULT '[]'::jsonb,
                    experience_points INTEGER DEFAULT 0,
                    credits INTEGER DEFAULT 100,
                    last_bonus_date VARCHAR(20),
                    last_otp_sent TIMESTAMP WITH TIME ZONE,
                    subscription_plan TEXT DEFAULT 'free',
                    subscription_expires_at TIMESTAMP WITH TIME ZONE,
                    needs_upgrade BOOLEAN DEFAULT FALSE
                );
                
                -- Migration: ensure columns exist if table was created earlier
                DO $$ 
                BEGIN 
                    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name='users' AND column_name='hashed_password') THEN
                        ALTER TABLE users ADD COLUMN hashed_password TEXT;
                    END IF;
                    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name='users' AND column_name='last_otp_sent') THEN
                        ALTER TABLE users ADD COLUMN last_otp_sent TIMESTAMP WITH TIME ZONE;
                    END IF;
                    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name='users' AND column_name='last_bonus_date') THEN
                        ALTER TABLE users ADD COLUMN last_bonus_date VARCHAR(20);
                    END IF;
                    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name='users' AND column_name='credits') THEN
                        ALTER TABLE users ADD COLUMN credits INTEGER DEFAULT 100;
                    END IF;
                    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name='users' AND column_name='experience_points') THEN
                        ALTER TABLE users ADD COLUMN experience_points INTEGER DEFAULT 0;
                    END IF;
                    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name='users' AND column_name='current_task_id') THEN
                        ALTER TABLE users ADD COLUMN current_task_id TEXT DEFAULT 'basic-exploration';
                    END IF;
                    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name='users' AND column_name='current_step_index') THEN
                        ALTER TABLE users ADD COLUMN current_step_index INTEGER DEFAULT 0;
                    END IF;
                    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name='users' AND column_name='completed_tasks') THEN
                        ALTER TABLE users ADD COLUMN completed_tasks JSONB DEFAULT '[]'::jsonb;
                    END IF;
                    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name='users' AND column_name='ai_impressions') THEN
                        ALTER TABLE users ADD COLUMN ai_impressions TEXT DEFAULT 'Yeni bir öğrenci.';
                    END IF;
                    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name='users' AND column_name='performance_history') THEN
                        ALTER TABLE users ADD COLUMN performance_history JSONB DEFAULT '[]'::jsonb;
                    END IF;
                    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name='users' AND column_name='subscription_plan') THEN
                        ALTER TABLE users ADD COLUMN subscription_plan TEXT DEFAULT 'free';
                    END IF;
                    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name='users' AND column_name='total_interviews') THEN
                        ALTER TABLE users ADD COLUMN total_interviews INTEGER DEFAULT 0;
                    END IF;
                    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name='users' AND column_name='needs_upgrade') THEN
                        ALTER TABLE users ADD COLUMN needs_upgrade BOOLEAN DEFAULT FALSE;
                    END IF;
                    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name='users' AND column_name='daily_interviews') THEN
                        ALTER TABLE users ADD COLUMN daily_interviews INTEGER DEFAULT 0;
                    END IF;
                    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name='users' AND column_name='daily_ai_validations') THEN
                        ALTER TABLE users ADD COLUMN daily_ai_validations INTEGER DEFAULT 0;
                    END IF;
                    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name='users' AND column_name='last_limit_reset_date') THEN
                        ALTER TABLE users ADD COLUMN last_limit_reset_date VARCHAR(20);
                    END IF;
                END $$;

                CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);

                CREATE TABLE IF NOT EXISTS chat_history (
                    id SERIAL PRIMARY KEY,
                    session_id TEXT NOT NULL,
                    role VARCHAR(50) NOT NULL,
                    content TEXT NOT NULL,
                    timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
                );
                CREATE INDEX IF NOT EXISTS idx_chat_session ON chat_history(session_id);

                CREATE TABLE IF NOT EXISTS workspace_states (
                    id SERIAL PRIMARY KEY,
                    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
                    task_id TEXT NOT NULL,
                    cell_data JSONB DEFAULT '{}'::jsonb,
                    is_shared BOOLEAN DEFAULT FALSE,
                    share_token VARCHAR(100) UNIQUE,
                    last_modified TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
                );
                CREATE INDEX IF NOT EXISTS idx_workspace_user_task ON workspace_states(user_id, task_id);

                CREATE TABLE IF NOT EXISTS global_stats (
                    id SERIAL PRIMARY KEY,
                    month VARCHAR(7) UNIQUE NOT NULL,
                    total_credits_consumed INTEGER DEFAULT 0,
                    total_users INTEGER DEFAULT 0,
                    hard_limit INTEGER DEFAULT 1000000
                );
            """)
            
            # Initialize Skill Graph tables
            init_skill_graph_tables(conn)
            
            extras.register_default_jsonb(conn_or_curs=conn)
            
            print("INFO: Database schema initialized successfully.")
    except Exception as e:
        print(f"ERROR: Failed to initialize database: {e}")
    finally:
        conn.autocommit = False
        connection_pool.putconn(conn)
# Legacy support/compatibility helpers
class User:
    def __init__(self, data):
        self.id = None
        self.email = None
        self.hashed_password = None
        self.credits = 0
        self.current_task_id = "basic-exploration"
        self.current_step_index = 0
        self.completed_tasks = []
        self.ai_impressions = "Yeni bir öğrenci."
        self.performance_history = []
        self.experience_points = 0
        self.last_bonus_date = None
        self.last_otp_sent = None
        self.subscription_plan = "free"
        self.total_interviews = 0
        self.subscription_expires_at = None
        self.needs_upgrade = False
        self.daily_interviews = 0
        self.daily_ai_validations = 0
        self.last_limit_reset_date = None
        
        if data:
            self.__dict__.update(data)

def get_db():
    """Compatible wrapper for get_db_conn."""
    yield from get_db_conn()
