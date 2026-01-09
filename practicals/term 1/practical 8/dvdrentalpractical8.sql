CREATE DATABASE dvd_rental_practical8;
USE dvd_rental_practical8;
CREATE TABLE Branch (
    branch_number INT PRIMARY KEY,
    street VARCHAR(100) NOT NULL,
    city VARCHAR(50) NOT NULL,
    state VARCHAR(50) NOT NULL,
    zip_code VARCHAR(20) NOT NULL,
    telephone VARCHAR(20) NOT NULL
);

CREATE TABLE Staff (
    staff_number INT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    position VARCHAR(50) NOT NULL,  -- e.g., Manager, Assistant
    salary DECIMAL(10, 2) NOT NULL,
    branch_number INT NOT NULL,
    FOREIGN KEY (branch_number) REFERENCES Branch(branch_number)
);

ALTER TABLE Branch ADD COLUMN manager_staff_number INT;
ALTER TABLE Branch ADD CONSTRAINT fk_manager 
    FOREIGN KEY (manager_staff_number) REFERENCES Staff(staff_number);
ALTER TABLE Branch ADD CONSTRAINT unique_manager UNIQUE (manager_staff_number);

CREATE TABLE DVD (
    dvd_number INT PRIMARY KEY,
    catalog_number VARCHAR(50) NOT NULL,
    title VARCHAR(200) NOT NULL,
    category ENUM('Action', 'Adult', 'Children', 'Drama', 'Horror', 'Sci-Fi') NOT NULL,
    daily_rental DECIMAL(5,2) NOT NULL,
    cost DECIMAL(8,2) NOT NULL,
    status ENUM('Available', 'Rented', 'Damaged') DEFAULT 'Available',
    actors TEXT,  -- Comma-separated or JSON list of main actors
    director VARCHAR(100),
    branch_number INT NOT NULL,
    FOREIGN KEY (branch_number) REFERENCES Branch(branch_number)
);

CREATE TABLE Member (
    member_number INT PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    address TEXT NOT NULL,
    registration_date DATE NOT NULL,
    branch_number INT NOT NULL,
    FOREIGN KEY (branch_number) REFERENCES Branch(branch_number)
);

CREATE TABLE Rental (
    rental_number INT PRIMARY KEY,
    date_rented_out DATE NOT NULL,
    date_returned DATE,  
    member_number INT NOT NULL,
    dvd_number INT NOT NULL,
    member_full_name VARCHAR(100) NOT NULL,
    title VARCHAR(200) NOT NULL,
    daily_rental DECIMAL(5,2) NOT NULL,
    FOREIGN KEY (member_number) REFERENCES Member(member_number),
    FOREIGN KEY (dvd_number) REFERENCES DVD(dvd_number)
);

CREATE INDEX idx_dvd_title ON DVD(title);
CREATE INDEX idx_dvd_status ON DVD(status);
CREATE INDEX idx_rental_member ON Rental(member_number);
CREATE INDEX idx_rental_dates ON Rental(date_rented_out, date_returned);

CREATE VIEW Current_Rentals AS
SELECT 
    r.rental_number,
    r.date_rented_out,
    m.member_number,
    m.first_name + ' ' + m.last_name AS member_name,
    d.dvd_number,
    d.title,
    b.city AS branch_city
FROM Rental r
JOIN Member m ON r.member_number = m.member_number
JOIN DVD d ON r.dvd_number = d.dvd_number
JOIN Branch b ON m.branch_number = b.branch_number
WHERE r.date_returned IS NULL;
