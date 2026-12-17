-- Initial MySQL setup for EduRoute
CREATE DATABASE IF NOT EXISTS eduroute CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
GRANT ALL PRIVILEGES ON eduroute.* TO 'eduroute_user'@'%';
FLUSH PRIVILEGES;
