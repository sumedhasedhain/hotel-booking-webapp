CREATE DATABASE IF NOT EXISTS british_db;
USE british_db;

-- Users table
CREATE TABLE users(
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    role VARCHAR(10) DEFAULT 'user',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Hotels table
CREATE TABLE hotels(
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    city VARCHAR(50) NOT NULL,
    region VARCHAR(50) NOT NULL,
    total_rooms INT NOT NULL,
    peak_season_price DECIMAL(10, 2) NOT NULL,
    off_season_price DECIMAL(10, 2) NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert all 17 hotels from Table 1
INSERT INTO hotels (name, city, region, total_rooms, peak_season_price, off_season_price, description) VALUES
('World Hotels Aberdeen', 'Aberdeen', 'Scotland', 90, 140.00, 70.00, 'Premium hotel in Aberdeen with excellent amenities'),
('World Hotels Belfast', 'Belfast', 'Northern Ireland', 80, 130.00, 70.00, 'Modern hotel in the heart of Belfast'),
('World Hotels Birmingham', 'Birmingham', 'England', 110, 150.00, 75.00, 'Comfortable stay in Birmingham city center'),
('World Hotels Bristol', 'Bristol', 'England', 100, 140.00, 70.00, 'Contemporary hotel in historic Bristol'),
('World Hotels Cardiff', 'Cardiff', 'Wales', 90, 130.00, 70.00, 'Elegant hotel in the Welsh capital'),
('World Hotels Edinburgh', 'Edinburgh', 'Scotland', 120, 160.00, 80.00, 'Luxury accommodation in Edinburgh'),
('World Hotels Glasgow', 'Glasgow', 'Scotland', 140, 150.00, 75.00, 'Stylish hotel in vibrant Glasgow'),
('World Hotels London', 'London', 'England', 160, 200.00, 100.00, 'Premier hotel in central London'),
('World Hotels Manchester', 'Manchester', 'England', 150, 180.00, 90.00, 'Modern hotel in Manchester city'),
('World Hotels New Castle', 'New Castle', 'England', 90, 120.00, 70.00, 'Comfortable stay in Newcastle'),
('World Hotels Norwich', 'Norwich', 'England', 90, 130.00, 70.00, 'Cozy hotel in Norwich'),
('World Hotels Nottingham', 'Nottingham', 'England', 110, 130.00, 70.00, 'Quality hotel in Nottingham'),
('World Hotels Oxford', 'Oxford', 'England', 90, 180.00, 90.00, 'Historic hotel in Oxford'),
('World Hotels Plymouth', 'Plymouth', 'England', 80, 180.00, 90.00, 'Seaside hotel in Plymouth'),
('World Hotels Swansea', 'Swansea', 'Wales', 70, 130.00, 70.00, 'Waterfront hotel in Swansea'),
('World Hotels Bournemouth', 'Bournemouth', 'England', 90, 130.00, 70.00, 'Beach resort hotel in Bournemouth'),
('World Hotels Kent', 'Kent', 'England', 100, 140.00, 80.00, 'Charming hotel in Kent');

-- Room Types table
CREATE TABLE room_types(
    id INT PRIMARY KEY AUTO_INCREMENT,
    type_name VARCHAR(20) NOT NULL UNIQUE,
    max_guests INT NOT NULL,
    price_multiplier DECIMAL(3, 2) NOT NULL,
    description TEXT
);

INSERT INTO room_types (type_name, max_guests, price_multiplier, description) VALUES
('Standard', 1, 1.00, 'Standard room for single occupancy'),
('Double', 2, 1.20, 'Double room with 20% premium, can accommodate 2 guests'),
('Family', 4, 1.50, 'Family room with 50% premium, can accommodate up to 4 guests');

-- Rooms table
CREATE TABLE rooms(
    id INT PRIMARY KEY AUTO_INCREMENT,
    hotel_id INT NOT NULL,
    room_number VARCHAR(10) NOT NULL,
    room_type_id INT NOT NULL,
    has_wifi BOOLEAN DEFAULT TRUE,
    has_minibar BOOLEAN DEFAULT TRUE,
    has_tv BOOLEAN DEFAULT TRUE,
    has_breakfast BOOLEAN DEFAULT TRUE,
    status VARCHAR(20) DEFAULT 'available',
    FOREIGN KEY (hotel_id) REFERENCES hotels(id) ON DELETE CASCADE,
    FOREIGN KEY (room_type_id) REFERENCES room_types(id),
    UNIQUE KEY unique_room (hotel_id, room_number)
);

-- Bookings table
CREATE TABLE bookings(
    id INT PRIMARY KEY AUTO_INCREMENT,
    booking_reference VARCHAR(20) NOT NULL UNIQUE,
    user_id INT NOT NULL,
    hotel_id INT NOT NULL,
    check_in_date DATE NOT NULL,
    check_out_date DATE NOT NULL,
    number_of_guests INT NOT NULL,
    number_of_nights INT NOT NULL,
    total_price DECIMAL(10, 2) NOT NULL,
    advance_discount_percent INT DEFAULT 0,
    discount_amount DECIMAL(10, 2) DEFAULT 0,
    final_price DECIMAL(10, 2) NOT NULL,
    booking_status VARCHAR(20) DEFAULT 'confirmed',
    cancellation_charge DECIMAL(10, 2) DEFAULT 0,
    booking_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    cancelled_at TIMESTAMP NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (hotel_id) REFERENCES hotels(id) ON DELETE CASCADE
);

-- Booking Rooms (many-to-many relationship between bookings and rooms)
CREATE TABLE booking_rooms(
    id INT PRIMARY KEY AUTO_INCREMENT,
    booking_id INT NOT NULL,
    room_id INT NOT NULL,
    room_type VARCHAR(20) NOT NULL,
    number_of_guests INT NOT NULL,
    room_price DECIMAL(10, 2) NOT NULL,
    extra_guest_charge DECIMAL(10, 2) DEFAULT 0,
    total_room_price DECIMAL(10, 2) NOT NULL,
    FOREIGN KEY (booking_id) REFERENCES bookings(id) ON DELETE CASCADE,
    FOREIGN KEY (room_id) REFERENCES rooms(id) ON DELETE CASCADE
);

SELECT * FROM users;
DESC users;
