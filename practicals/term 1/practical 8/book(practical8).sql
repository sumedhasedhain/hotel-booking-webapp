CREATE DATABASE practical8; 
USE practical8; 
CREATE TABLE Book (
    ISBN VARCHAR(13) PRIMARY KEY,
    Title VARCHAR(255) NOT NULL,
    Edition INT,
    YearOfPublication INT
);

CREATE TABLE Borrower (
    BorrowerNumber INT PRIMARY KEY,
    Name VARCHAR(100) NOT NULL,
    Address VARCHAR(255)
);

CREATE TABLE Copy (
    CopyNumber INT PRIMARY KEY,
    Status VARCHAR(20) NOT NULL,
    AllowableLoanPeriod INT NOT NULL,
    ISBN VARCHAR(13) NOT NULL,
    FOREIGN KEY (ISBN) REFERENCES Book(ISBN)
);

CREATE TABLE Loan (
    LoanNumber INT PRIMARY KEY,
    LoanDate DATE NOT NULL,
    ReturnDate DATE,
    BorrowerNumber INT NOT NULL,
    CopyNumber INT NOT NULL,
    FOREIGN KEY (BorrowerNumber) REFERENCES Borrower(BorrowerNumber),
    FOREIGN KEY (CopyNumber) REFERENCES Copy(CopyNumber)
);
