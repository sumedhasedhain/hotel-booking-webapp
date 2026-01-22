show databases;

use sacstrsx_24071223;

show tables;

DROP TABLE IF EXISTS booking_rooms;
DROP TABLE IF EXISTS bookings;
DROP TABLE IF EXISTS room_types;
DROP TABLE IF EXISTS hotels;
DROP TABLE IF EXISTS users;

SHOW TABLES;

select * from users;
select * from bookings;

update users set role='admin' where id=1;
update users set is_active=1 where id=1;

CREATE TABLE users (
  id int NOT NULL AUTO_INCREMENT PRIMARY KEY,
  username varchar(50) NOT NULL UNIQUE,
  password varchar(255) NOT NULL,
  email varchar(100) NOT NULL UNIQUE,
  role varchar(10) DEFAULT 'user',
  is_active BOOLEAN DEFAULT FALSE,
  created_at timestamp NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE hotels (
  id int NOT NULL AUTO_INCREMENT PRIMARY KEY,
  name varchar(100) NOT NULL,
  city varchar(50) NOT NULL,
  region varchar(50) NOT NULL,
  total_rooms int NOT NULL,
  peak_season_price decimal(10,2) NOT NULL,
  off_season_price decimal(10,2) NOT NULL,
  description text,
  created_at timestamp NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE currencies (
  currency_code VARCHAR(3) PRIMARY KEY,
  currency_name VARCHAR(50) NOT NULL,
  symbol VARCHAR(5) NOT NULL,
  is_active BOOLEAN DEFAULT TRUE,
  created_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE bookings (
  id int NOT NULL AUTO_INCREMENT PRIMARY KEY,
  booking_reference varchar(20) NOT NULL UNIQUE,
  user_id int NOT NULL,
  hotel_id int NOT NULL,
  check_in_date date NOT NULL,
  check_out_date date NOT NULL,
  number_of_nights int NOT NULL,
  total_price decimal(10,2) NOT NULL,
  currency_code VARCHAR(3) DEFAULT 'GBP',
  exchange_rate DECIMAL(10,4) DEFAULT 1.0000,
  total_price_gbp DECIMAL(10,2) NOT NULL,
  booking_status varchar(20) DEFAULT 'confirmed',
  booking_date timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  FOREIGN KEY (hotel_id) REFERENCES hotels(id) ON DELETE CASCADE,
  FOREIGN KEY (currency_code) REFERENCES currencies(currency_code) ON DELETE SET NULL
);

CREATE TABLE room_types (
  id int NOT NULL AUTO_INCREMENT PRIMARY KEY,
  type_name varchar(20) NOT NULL UNIQUE,
  max_guests int NOT NULL,
  price_multiplier decimal(3,2) NOT NULL,
  description text
);

CREATE TABLE booking_rooms (
  id int NOT NULL AUTO_INCREMENT PRIMARY KEY,
  booking_id int NOT NULL,
  room_type_id int NOT NULL,
  room_price decimal(10,2) NOT NULL,
  FOREIGN KEY (booking_id) REFERENCES bookings(id) ON DELETE CASCADE,
  FOREIGN KEY (room_type_id) REFERENCES room_types(id)
);

CREATE TABLE exchange_rates (
  id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  from_currency VARCHAR(3) NOT NULL,
  to_currency VARCHAR(3) NOT NULL,
  rate DECIMAL(10,4) NOT NULL,
  effective_from DATETIME NOT NULL,
  created_by INT,
  created_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (from_currency) REFERENCES currencies(currency_code) ON DELETE CASCADE,
  FOREIGN KEY (to_currency) REFERENCES currencies(currency_code) ON DELETE CASCADE,
  FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE SET NULL,
  UNIQUE KEY unique_currency_pair (from_currency, to_currency)
);


INSERT INTO hotels (name, city, region, total_rooms, peak_season_price, off_season_price, description) VALUES
('World Hotels Aberdeen', 'Aberdeen', 'Scotland', 90, 140.00, 70.00, 'Premium hotel in Aberdeen'),
('World Hotels Belfast', 'Belfast', 'Northern Ireland', 80, 130.00, 70.00, 'Modern hotel in Belfast'),
('World Hotels Birmingham', 'Birmingham', 'England', 110, 150.00, 75.00, 'Comfortable stay in Birmingham'),
('World Hotels Bristol', 'Bristol', 'England', 100, 140.00, 70.00, 'Contemporary hotel in Bristol'),
('World Hotels Cardiff', 'Cardiff', 'Wales', 90, 130.00, 70.00, 'Elegant hotel in Cardiff'),
('World Hotels Edinburgh', 'Edinburgh', 'Scotland', 120, 160.00, 80.00, 'Luxury accommodation in Edinburgh'),
('World Hotels Glasgow', 'Glasgow', 'Scotland', 140, 150.00, 75.00, 'Stylish hotel in Glasgow'),
('World Hotels London', 'London', 'England', 160, 200.00, 100.00, 'Premier hotel in London'),
('World Hotels Manchester', 'Manchester', 'England', 150, 180.00, 90.00, 'Modern hotel in Manchester'),
('World Hotels New Castle', 'New Castle', 'England', 90, 120.00, 70.00, 'Comfortable stay in Newcastle'),
('World Hotels Norwich', 'Norwich', 'England', 90, 130.00, 70.00, 'Cozy hotel in Norwich'),
('World Hotels Nottingham', 'Nottingham', 'England', 110, 130.00, 70.00, 'Quality hotel in Nottingham'),
('World Hotels Oxford', 'Oxford', 'England', 90, 180.00, 90.00, 'Historic hotel in Oxford'),
('World Hotels Plymouth', 'Plymouth', 'England', 80, 180.00, 90.00, 'Seaside hotel in Plymouth'),
('World Hotels Swansea', 'Swansea', 'Wales', 70, 130.00, 70.00, 'Waterfront hotel in Swansea'),
('World Hotels Bournemouth', 'Bournemouth', 'England', 90, 130.00, 70.00, 'Beach resort in Bournemouth'),
('World Hotels Kent', 'Kent', 'England', 100, 140.00, 80.00, 'Charming hotel in Kent');

INSERT INTO room_types (type_name, max_guests, price_multiplier, description) VALUES
('Standard', 1, 1.00, 'Standard room'),
('Double', 2, 1.20, 'Double room (20% extra)'),
('Family', 4, 1.50, 'Family room (50% extra)');

-- Insert default currencies
INSERT INTO currencies (currency_code, currency_name, symbol, is_active) VALUES
('GBP', 'British Pound', '£', TRUE),
('USD', 'US Dollar', '$', TRUE),
('EUR', 'Euro', '€', TRUE),
('NPR', 'Nepali Rupee', 'Npr', TRUE);

-- Insert default exchange rates (GBP as base)
INSERT INTO exchange_rates (from_currency, to_currency, rate, effective_from) VALUES
('GBP', 'GBP', 1.0000, NOW()),
('GBP', 'USD', 1.2700, NOW()),
('GBP', 'EUR', 1.1650, NOW()),
('GBP', 'NPR', 170.5000, NOW()),
('USD', 'GBP', 0.7874, NOW()),
('EUR', 'GBP', 0.8584, NOW()),
('NPR', 'GBP', 0.0059, NOW());
