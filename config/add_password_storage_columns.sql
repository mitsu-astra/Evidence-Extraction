-- MIGRATION: Add password storage columns to forensic_users table
-- Run this in your Supabase SQL Editor to enable password storage

-- Add columns for storing password hashes
ALTER TABLE forensic_users 
ADD COLUMN IF NOT EXISTS current_password_hash TEXT,
ADD COLUMN IF NOT EXISTS password_updated_at TIMESTAMP WITH TIME ZONE;

-- Create index for faster password lookups
CREATE INDEX IF NOT EXISTS idx_forensic_users_password_updated 
ON forensic_users(password_updated_at);

-- Update existing users to set password_updated_at to current time
UPDATE forensic_users 
SET password_updated_at = NOW()
WHERE password_updated_at IS NULL;

-- Confirmation
SELECT 'Migration complete! Password storage columns added successfully.' AS status;
