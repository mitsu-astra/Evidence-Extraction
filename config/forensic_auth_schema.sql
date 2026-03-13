-- CUSTOM AUTHENTICATION SCHEMA FOR FORENSIC PLATFORM
-- Run this in your Supabase SQL Editor

-- Users table with UID and metadata
CREATE TABLE IF NOT EXISTS forensic_users (
    id BIGSERIAL PRIMARY KEY,
    uid TEXT UNIQUE NOT NULL,
    email TEXT UNIQUE NOT NULL,
    full_name TEXT,
    department TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    last_login TIMESTAMP WITH TIME ZONE,
    is_active BOOLEAN DEFAULT true,
    current_password_hash TEXT,
    password_updated_at TIMESTAMP WITH TIME ZONE,
    
    -- Constraint: email must end with @kmit.edu.in (configurable in app)
    CONSTRAINT email_domain_check CHECK (email LIKE '%@kmit.edu.in')
);

-- Index for fast UID lookup
CREATE INDEX IF NOT EXISTS idx_forensic_users_uid ON forensic_users(uid);
CREATE INDEX IF NOT EXISTS idx_forensic_users_email ON forensic_users(email);
CREATE INDEX IF NOT EXISTS idx_forensic_users_password_updated ON forensic_users(password_updated_at);

-- Password logs (optional - for audit)
CREATE TABLE IF NOT EXISTS forensic_password_logs (
    id BIGSERIAL PRIMARY KEY,
    uid TEXT NOT NULL,
    generated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    used BOOLEAN DEFAULT false,
    FOREIGN KEY (uid) REFERENCES forensic_users(uid) ON DELETE CASCADE
);

-- Function to generate UID automatically
CREATE OR REPLACE FUNCTION generate_uid()
RETURNS TEXT AS $$
DECLARE
    new_uid TEXT;
    exists BOOLEAN;
BEGIN
    LOOP
        -- Generate UID: FORN + 6 random digits
        new_uid := 'FORN' || LPAD(FLOOR(RANDOM() * 1000000)::TEXT, 6, '0');
        
        -- Check if UID already exists
        SELECT EXISTS(SELECT 1 FROM forensic_users WHERE uid = new_uid) INTO exists;
        
        -- If unique, exit loop
        EXIT WHEN NOT exists;
    END LOOP;
    
    RETURN new_uid;
END;
$$ LANGUAGE plpgsql;

-- Disable RLS for development (enable later for production)
ALTER TABLE forensic_users DISABLE ROW LEVEL SECURITY;
ALTER TABLE forensic_password_logs DISABLE ROW LEVEL SECURITY;

-- Sample data (optional - remove in production)
-- INSERT INTO forensic_users (uid, email, full_name, department) VALUES
-- ('FORN123456', 'student1@kmit.edu.in', 'John Doe', 'CSE'),
-- ('FORN654321', 'faculty@kmit.edu.in', 'Jane Smith', 'ECE');
