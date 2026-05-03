-- =========================================================
-- REAL ESTATE MANAGEMENT SYSTEM (PROPVAULT)
-- MySQL Database Creation Script
-- =========================================================

-- 1. Drop the database if it already exists to start clean
DROP DATABASE IF EXISTS realestate;

-- 2. Create the new database
CREATE DATABASE realestate;

-- 3. Use the newly created database
USE realestate;

-- =========================================================
-- CREATE TABLES
-- =========================================================

-- Property_Type Table
CREATE TABLE Property_Type (
    Type_ID INT AUTO_INCREMENT PRIMARY KEY,
    Type_Name VARCHAR(50) NOT NULL
);

-- Location Table
CREATE TABLE Location (
    Location_ID INT AUTO_INCREMENT PRIMARY KEY,
    City VARCHAR(100) NOT NULL,
    State VARCHAR(100) NOT NULL
);

-- Agent Table
CREATE TABLE Agent (
    Agent_ID INT AUTO_INCREMENT PRIMARY KEY,
    Name VARCHAR(100) NOT NULL,
    Phone VARCHAR(20) NOT NULL,
    Email VARCHAR(100) NOT NULL UNIQUE,
    Commission DECIMAL(5,2) NOT NULL
);

-- Client Table
CREATE TABLE Client (
    Client_ID INT AUTO_INCREMENT PRIMARY KEY,
    Name VARCHAR(100) NOT NULL,
    Phone VARCHAR(20) NOT NULL,
    Email VARCHAR(100) NOT NULL UNIQUE,
    Budget DECIMAL(15,2) NOT NULL
);

-- Property Table
CREATE TABLE Property (
    Property_ID INT AUTO_INCREMENT PRIMARY KEY,
    Title VARCHAR(200) NOT NULL,
    Price DECIMAL(15,2) NOT NULL,
    Size INT NOT NULL, -- Assuming sq ft or sqm
    Status VARCHAR(50) NOT NULL, -- e.g., 'Available', 'Sold', 'Rented'
    Type_ID INT NOT NULL,
    Location_ID INT NOT NULL,
    Agent_ID INT,
    FOREIGN KEY (Type_ID) REFERENCES Property_Type(Type_ID) ON DELETE RESTRICT,
    FOREIGN KEY (Location_ID) REFERENCES Location(Location_ID) ON DELETE RESTRICT,
    FOREIGN KEY (Agent_ID) REFERENCES Agent(Agent_ID) ON DELETE SET NULL
);

-- Transaction Table
CREATE TABLE Transaction (
    Transaction_ID INT AUTO_INCREMENT PRIMARY KEY,
    Property_ID INT NOT NULL,
    Client_ID INT NOT NULL,
    Agent_ID INT,
    Date DATE NOT NULL,
    Type VARCHAR(50) NOT NULL, -- e.g., 'Sale', 'Rent'
    FOREIGN KEY (Property_ID) REFERENCES Property(Property_ID) ON DELETE RESTRICT,
    FOREIGN KEY (Client_ID) REFERENCES Client(Client_ID) ON DELETE RESTRICT,
    FOREIGN KEY (Agent_ID) REFERENCES Agent(Agent_ID) ON DELETE SET NULL
);

-- Inquiry Table
CREATE TABLE Inquiry (
    Inquiry_ID INT AUTO_INCREMENT PRIMARY KEY,
    Client_ID INT NOT NULL,
    Property_ID INT NOT NULL,
    Date DATE NOT NULL,
    Message TEXT,
    FOREIGN KEY (Client_ID) REFERENCES Client(Client_ID) ON DELETE CASCADE,
    FOREIGN KEY (Property_ID) REFERENCES Property(Property_ID) ON DELETE CASCADE
);

-- Payment Table
CREATE TABLE Payment (
    Payment_ID INT AUTO_INCREMENT PRIMARY KEY,
    Transaction_ID INT NOT NULL,
    Amount DECIMAL(15,2) NOT NULL,
    Payment_Date DATE NOT NULL,
    Mode VARCHAR(50) NOT NULL, -- e.g., 'Credit Card', 'Bank Transfer', 'Cash'
    FOREIGN KEY (Transaction_ID) REFERENCES Transaction(Transaction_ID) ON DELETE CASCADE
);

-- =========================================================
-- INSERT SAMPLE DATA
-- =========================================================

-- Insert Property Types
INSERT INTO Property_Type (Type_Name) VALUES 
('Apartment'), 
('House'), 
('Villa'), 
('Commercial'), 
('Land');

-- Insert Locations
INSERT INTO Location (City, State) VALUES 
('New York', 'NY'), 
('Los Angeles', 'CA'), 
('Chicago', 'IL'), 
('Houston', 'TX'), 
('Miami', 'FL');

-- Insert Agents
INSERT INTO Agent (Name, Phone, Email, Commission) VALUES 
('Alice Smith', '555-0101', 'alice@propvault.com', 5.00),
('Bob Johnson', '555-0102', 'bob@propvault.com', 4.50),
('Charlie Davis', '555-0103', 'charlie@propvault.com', 6.00);

-- Insert Clients
INSERT INTO Client (Name, Phone, Email, Budget) VALUES 
('David Wilson', '555-0201', 'david.w@example.com', 500000.00),
('Eva Green', '555-0202', 'eva.g@example.com', 1200000.00),
('Frank White', '555-0203', 'frank.w@example.com', 850000.00);

-- Insert Properties
INSERT INTO Property (Title, Price, Size, Status, Type_ID, Location_ID, Agent_ID) VALUES 
('Modern Downtown Apartment', 450000.00, 1200, 'Available', 1, 1, 1),
('Luxury Beachfront Villa', 2500000.00, 4500, 'Available', 3, 5, 2),
('Cozy Suburban House', 350000.00, 2000, 'Sold', 2, 3, 1),
('Prime Commercial Space', 1500000.00, 5000, 'Available', 4, 4, 3),
('Spacious Family Home', 800000.00, 3200, 'Available', 2, 2, 2);

-- Insert Transactions
INSERT INTO Transaction (Property_ID, Client_ID, Agent_ID, Date, Type) VALUES 
(3, 1, 1, '2023-10-15', 'Sale');

-- Insert Payments
INSERT INTO Payment (Transaction_ID, Amount, Payment_Date, Mode) VALUES 
(1, 350000.00, '2023-10-16', 'Bank Transfer');

-- Insert Inquiries
INSERT INTO Inquiry (Client_ID, Property_ID, Date, Message) VALUES 
(2, 2, '2023-11-01', 'I am very interested in this beachfront villa. Can we schedule a tour?'),
(3, 5, '2023-11-05', 'Is the price negotiable for this family home?');

-- =========================================================
-- END OF SCRIPT
-- =========================================================
