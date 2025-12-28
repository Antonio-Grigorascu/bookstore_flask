ALTER USER 'root'@'localhost' IDENTIFIED WITH mysql_native_password BY 'rootpa55';
FLUSH PRIVILEGES;

SELECT VERSION();

CREATE DATABASE BookLibrary;
SHOW DATABASES;


SELECT DATABASE();
USE booklibrary;
SHOW TABLES;


CREATE TABLE authors (
    ID INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    nationality VARCHAR(100),
    birthYear INT,
    deathYear INT NULL
);

ALTER TABLE authors
    CHANGE birthYear birth_year INT,
    CHANGE deathYear death_year INT NULL;

CREATE TABLE genres (
    ID INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL
);

CREATE TABLE books (
    ID INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    ISBN VARCHAR(13) UNIQUE NOT NULL,
    publication_year INT,
    pages INT,
    authorID INT,
    genreID INT,
    FOREIGN KEY (authorID) REFERENCES authors(ID),
    FOREIGN KEY (genreID) REFERENCES genres(ID)
);

CREATE TABLE subscriptions (
    ID INT AUTO_INCREMENT PRIMARY KEY,
    type VARCHAR(100) NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    discount DECIMAL(5, 2) CHECK (discount >= 0 AND discount <= 100),
    start_date DATE NOT NULL,
    end_date DATE NOT NULL
);

ALTER TABLE subscriptions
ADD CONSTRAINT chk_dates CHECK (end_date >= start_date);


CREATE TABLE readers (
    ID INT AUTO_INCREMENT PRIMARY KEY,
    firstName VARCHAR(255) NOT NULL,
    lastName VARCHAR(255) NOT NULL,
    birthDate DATE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    phoneNumber VARCHAR(15),
    subscriptionID INT,
    FOREIGN KEY (subscriptionID) REFERENCES subscriptions(ID)
);

ALTER TABLE readers
    CHANGE firstName first_name VARCHAR(255) NOT NULL,
    CHANGE lastName last_name VARCHAR(255) NOT NULL,
    CHANGE birthDate birth_date DATE NOT NULL,
    CHANGE phoneNumber phone_number VARCHAR(15);


CREATE TABLE loans (
    ID INT AUTO_INCREMENT PRIMARY KEY,
    loan_date DATE NOT NULL,
    return_date DATE
);


/*  TABEL DE LEGATURA PENTRU RELATIA TIP 3  */
CREATE TABLE readers_loans_books (
    readerID INT,
    loanID INT,
    bookID INT,
    CONSTRAINT pk PRIMARY KEY (readerID, loanID, bookID),
    FOREIGN KEY (readerID) REFERENCES readers(ID),
    FOREIGN KEY (loanID) REFERENCES loans(ID),
    FOREIGN KEY (bookID) REFERENCES books(ID)
);

INSERT INTO authors (name, nationality, birthYear, deathYear) VALUES
('George Orwell', 'British', 1903, 1950),
('J.K. Rowling', 'British', 1965, NULL),
('Gabriel García Márquez', 'Colombian', 1927, 2014);

INSERT INTO genres (name) VALUES
('Fiction'),
('Fantasy'),
('Historical Fiction'),
('Science Fiction');

INSERT INTO books (title, ISBN, publication_year, pages, authorID, genreID) VALUES
('1984', '9780451524935', 1949, 328, 1, 1),  -- George Orwell, Fiction
('Harry Potter and the Sorcerer\'s Stone', '9780747532699', 1997, 223, 2, 2),  -- J.K. Rowling, Fantasy
('One Hundred Years of Solitude', '9780060883287', 1967, 417, 3, 3);  -- Gabriel García Márquez, Historical Fiction

INSERT INTO subscriptions (type, price, discount, start_date, end_date) VALUES
('Regular', 9.99, 0, '2025-01-01', '2025-12-31'),
('Student', 9.99, 50, '2025-01-01', '2025-12-31');

INSERT INTO readers (firstName, lastName, birthDate, email, phoneNumber, subscriptionID) VALUES
('John', 'Doe', '1990-05-15', 'john.doe@example.com', '123-456-7890', 1),
('Jane', 'Smith', '1985-08-20', 'jane.smith@example.com', '987-654-3210', 2);

INSERT INTO loans (loan_date, return_date) VALUES
('2025-05-01', '2025-05-15'),
('2025-05-02', NULL);  -- This book is still on loan

INSERT INTO readers_loans_books (readerID, loanID, bookID) VALUES
(1, 1, 1),  -- John Doe borrowed 1984
(2, 2, 2);  -- Jane Smith borrowed Harry Potter


SELECT * FROM books;
SELECT * FROM genres;
SELECT * FROM authors;
SELECT * FROM readers;
SELECT * FROM subscriptions;
SELECT * FROM loans;
SELECT * FROM readers_loans_books;


DELETE FROM readers WHERE ID = 5;

/*  FUNCTIE  */
DELIMITER //

CREATE FUNCTION get_discounted_price(sub_id INT)
RETURNS DECIMAL(10,2)
DETERMINISTIC
BEGIN
    DECLARE full_price DECIMAL(10,2);
    DECLARE discount_rate DECIMAL(5,2);
    DECLARE final_price DECIMAL(10,2);

    SELECT price, discount INTO full_price, discount_rate
    FROM subscriptions
    WHERE ID = sub_id;

    SET final_price = full_price * (1 - discount_rate / 100);
    RETURN final_price;
END //

DELIMITER ;

SELECT get_discounted_price(2);


-- DROP FUNCTION get_discounted_price; 


/*  TRIGGER */
        
DELIMITER $$

CREATE TRIGGER prevent_reader_delete_with_loans
BEFORE DELETE ON readers
FOR EACH ROW
BEGIN
    IF EXISTS (
        SELECT 1
        FROM readers_loans_books rlb
        JOIN loans ON rlb.loanID = loans.ID
        WHERE rlb.readerID = OLD.ID AND loans.return_date IS NULL
    ) THEN
        -- Force error by inserting NULL into NOT NULL column
        INSERT INTO subscriptions(ID) VALUES (NULL);
    END IF;
END$$

DELIMITER ;


SELECT * FROM loans;




