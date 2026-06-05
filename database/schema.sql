CREATE DATABASE IF NOT EXISTS heartsync_db;
USE heartsync_db;

CREATE TABLE IF NOT EXISTS relationship_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name1 VARCHAR(100) NOT NULL,
    dob1 DATE NOT NULL,
    name2 VARCHAR(100) NOT NULL,
    dob2 DATE NOT NULL,
    result VARCHAR(50) NOT NULL,
    compatibility INT NOT NULL,
    zodiac_match VARCHAR(50) NOT NULL,
    numerology_match VARCHAR(50) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);