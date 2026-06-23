-- MySQL Schema
CREATE TABLE pest (
                      id BIGINT AUTO_INCREMENT PRIMARY KEY,
                      name VARCHAR(255) NOT NULL,
                      scientific_name VARCHAR(255),
                      feature TEXT,
                      risk_level INT,
                      image_url VARCHAR(512)
);

CREATE TABLE user (
                      id BIGINT AUTO_INCREMENT PRIMARY KEY,
                      username VARCHAR(255) UNIQUE NOT NULL,
                      password VARCHAR(255) NOT NULL,
                      email VARCHAR(255)
);