-- Minimal schema for DEV (docker-compose). Adjust to match production as needed.

CREATE TABLE IF NOT EXISTS users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(100) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  gateway_name VARCHAR(100) NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS products (
  Id INT AUTO_INCREMENT PRIMARY KEY,
  displayId VARCHAR(100),
  itemName VARCHAR(500),
  day VARCHAR(50),
  meal VARCHAR(100),
  time VARCHAR(50),
  calories VARCHAR(100),
  contents VARCHAR(1000),
  description VARCHAR(2000),
  send_status VARCHAR(50) DEFAULT 'pending',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  user_id INT NULL,
  food_type VARCHAR(100) NULL,
  INDEX idx_products_user (user_id),
  INDEX idx_products_display (displayId)
);

CREATE TABLE IF NOT EXISTS gateway_status (
  gateway_name VARCHAR(100) PRIMARY KEY,
  last_seen TIMESTAMP NOT NULL
);
