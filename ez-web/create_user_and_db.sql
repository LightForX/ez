-- Complete SQL script to create user and database
-- Run this in pgAdmin Query Tool or psql as the postgres superuser

-- Step 1: Drop user if exists (optional - only if recreating)
DROP USER IF EXISTS ezweb_user;

-- Step 2: Create user with password
-- Note: Single quotes in password must be doubled in SQL
CREATE USER ezweb_user WITH PASSWORD 'Purplehazewwq''#''1';

-- Step 3: Create database if it doesn't exist
CREATE DATABASE "Ez-Web";

-- Step 4: Grant database privileges
GRANT ALL PRIVILEGES ON DATABASE "Ez-Web" TO ezweb_user;

-- Step 5: Connect to the target database
\c "Ez-Web"

-- Step 6: Grant schema privileges
GRANT ALL ON SCHEMA public TO ezweb_user;
GRANT CREATE ON SCHEMA public TO ezweb_user;

-- Step 7: Verify (optional)
SELECT 'User and database created successfully!' AS status;
SELECT current_database(), current_user;
