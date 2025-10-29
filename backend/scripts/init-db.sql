-- PostgreSQL Initialization Script
-- This script runs automatically when the database is first created

-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm"; -- For text search

-- Set timezone
SET timezone = 'UTC';

-- Create custom types (if needed)
-- Example: CREATE TYPE user_status AS ENUM ('active', 'inactive', 'suspended');

-- Grant permissions
GRANT ALL PRIVILEGES ON DATABASE affiliate_db TO affiliate_user;

-- Log initialization
DO $$
BEGIN
    RAISE NOTICE 'Database initialized successfully at %', NOW();
END $$;

