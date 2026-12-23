create database hotel_management;
use hotel_management;

-- Create admin table
CREATE TABLE admins (
    admin_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create room types table
CREATE TABLE room_types (
    type_id INT AUTO_INCREMENT PRIMARY KEY,
    type_name VARCHAR(50) NOT NULL,
    capacity INT NOT NULL,
    description VARCHAR(255)
);

INSERT INTO room_types
(type_name, capacity, description)
VALUES
('Normal', 2, 'Normal room for two members'),
('Normal', 4, 'Normal room for four members'),
('Suite', 2, 'Suite room for two members'),
('Suite', 4, 'Suite room for four members');

-- Create rooms table
CREATE TABLE rooms (
    room_id INT AUTO_INCREMENT PRIMARY KEY,
    room_number VARCHAR(20) UNIQUE NOT NULL,
    type_id INT NOT NULL,
    ac_type ENUM('AC','Non-AC') NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    room_status ENUM(
        'Available',
        'Occupied',
        'Maintenance'
    ) DEFAULT 'Available',
    FOREIGN KEY (type_id)
        REFERENCES room_types(type_id)
);

INSERT INTO rooms
(room_number, type_id, ac_type, price)
VALUES
('101', 1, 'AC', 2500),
('102', 1, 'Non-AC', 1800),
('103', 2, 'AC', 3500),
('201', 3, 'AC', 5000),
('202', 4, 'AC', 7000);

-- Create guests table
CREATE TABLE guests (
    guest_id INT AUTO_INCREMENT PRIMARY KEY,
    guest_name VARCHAR(100) NOT NULL,
    phone VARCHAR(15) NOT NULL,
    email VARCHAR(100),
    address TEXT,
    id_proof VARCHAR(50),
    id_number VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
-- Create bookings table
CREATE TABLE bookings (
    booking_id INT AUTO_INCREMENT PRIMARY KEY,
    guest_id INT NOT NULL,
    room_id INT NOT NULL,
    check_in_date DATE NOT NULL,
    check_out_date DATE NOT NULL,
    adults INT NOT NULL,
    children INT DEFAULT 0,
    complimentary_food BOOLEAN DEFAULT FALSE,
    room_price DECIMAL(10,2) NOT NULL,
    total_amount DECIMAL(10,2),
    booking_status ENUM(
        'Booked',
        'Checked-In',
        'Checked-Out',
        'Cancelled'
    ) DEFAULT 'Booked',

    FOREIGN KEY (guest_id)
        REFERENCES guests(guest_id),

    FOREIGN KEY (room_id)
        REFERENCES rooms(room_id)
);
INSERT INTO bookings
(guest_id, room_id, check_in_date, check_out_date,
 adults, children, room_price, total_amount, booking_status)

SELECT
g.guest_id,
r.room_id,
'2026-12-23',
'2026-12-25',
2,
0,
r.price,
r.price * 2,
'Booked'

FROM guests g
JOIN rooms r
WHERE g.guest_name = 'Rahul Sharma'
AND r.room_number = '101';

INSERT INTO bookings
(guest_id, room_id, check_in_date, check_out_date,
 adults, children, room_price, total_amount, booking_status)

SELECT
g.guest_id,
r.room_id,
'2026-12-24',
'2026-12-27',
2,
1,
r.price,
r.price * 3,
'Booked'

FROM guests g
JOIN rooms r
WHERE g.guest_name = 'Priya Reddy'
AND r.room_number = '201';

-- Create restaurant menu table
CREATE TABLE food_menu (
    food_id INT AUTO_INCREMENT PRIMARY KEY,
    food_name VARCHAR(100) NOT NULL,
    category ENUM(
        'Indian',
        'Continental',
        'Chinese',
        'Beverages',
        'Desserts',
        'Snacks'
    ) NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    description VARCHAR(255)
);


-- INSERT INTO food_menu
-- VALUES
-- ('Veg Biryani', 'Indian', 250),
-- ('Paneer Butter Masala', 'Indian', 220),
-- ('Fried Rice', 'Chinese', 180),
-- ('Noodles', 'Chinese', 150),
-- ('Pasta', 'Continental', 250),
-- ('Coffee', 'Beverages', 80);

-- Create restaurant orders table
CREATE TABLE restaurant_orders (
    order_id INT AUTO_INCREMENT PRIMARY KEY,
    guest_id INT NOT NULL,
    booking_id INT,
    order_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    total_amount DECIMAL(10,2) DEFAULT 0,
    payment_status ENUM(
        'Pending',
        'Paid'
    ) DEFAULT 'Pending',

    FOREIGN KEY (guest_id)
        REFERENCES guests(guest_id),

    FOREIGN KEY (booking_id)
        REFERENCES bookings(booking_id)
);
INSERT INTO restaurant_orders
(guest_id, order_date, total_amount, payment_status)

SELECT guest_id, NOW(), 500, 'Paid'
FROM guests
WHERE guest_name = 'Rahul Sharma';

-- Create restaurant order items table
CREATE TABLE order_items (
    item_id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    food_id INT NOT NULL,
    quantity INT NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    subtotal DECIMAL(10,2) NOT NULL,

    FOREIGN KEY (order_id)
        REFERENCES restaurant_orders(order_id),

    FOREIGN KEY (food_id)
        REFERENCES food_menu(food_id)
);
INSERT INTO order_items
(order_id, food_id, quantity, price, subtotal)

SELECT
o.order_id,
f.food_id,
2,
f.price,
f.price * 2

FROM restaurant_orders o
JOIN guests g ON o.guest_id = g.guest_id
JOIN food_menu f ON f.food_name = 'Chicken Biryani'

WHERE g.guest_name = 'Rahul Sharma'
ORDER BY o.order_id DESC
LIMIT 1;
INSERT INTO housekeeping
(room_id, task_description, assigned_staff, task_date, task_status)

SELECT room_id, 'Room Cleaning', 'Priya',
'2026-12-23', 'Pending'
FROM rooms WHERE room_number = '101'

UNION ALL

SELECT room_id, 'Bed Sheet Changing', 'Anitha',
'2026-12-23', 'Completed'
FROM rooms WHERE room_number = '102'

UNION ALL

SELECT room_id, 'Bathroom Cleaning', 'Suma',
'2026-12-23', 'In Progress'
FROM rooms WHERE room_number = '103'

UNION ALL

SELECT room_id, 'Deep Cleaning', 'Rani',
'2026-12-23', 'Pending'
FROM rooms WHERE room_number = '201';

-- Create housekeeping table
CREATE TABLE housekeeping (
    task_id INT AUTO_INCREMENT PRIMARY KEY,
    room_id INT NOT NULL,
    task_description VARCHAR(255),
    assigned_staff VARCHAR(100),
    task_date DATE,
    task_status ENUM(
        'Pending',
        'In Progress',
        'Completed'
    ) DEFAULT 'Pending',

    FOREIGN KEY (room_id)
        REFERENCES rooms(room_id)
);

-- Create payments table
CREATE TABLE payments (
    payment_id INT AUTO_INCREMENT PRIMARY KEY,
    booking_id INT NOT NULL,
    payment_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    amount DECIMAL(10,2) NOT NULL,
    payment_method ENUM(
        'Cash',
        'UPI',
        'Card',
        'Online'
    ),
    payment_status ENUM(
        'Pending',
        'Paid',
        'Refunded'
    ) DEFAULT 'Paid',

    FOREIGN KEY (booking_id)
        REFERENCES bookings(booking_id)
);

INSERT INTO payments
(booking_id, payment_date, amount, payment_method, payment_status)

SELECT booking_id, NOW(), total_amount, 'UPI', 'Paid'
FROM bookings
ORDER BY booking_id DESC
LIMIT 1;
select * from guests;

USE hotel_management;

SELECT * FROM admins;

USE hotel_management;

SELECT DATABASE();

SELECT username FROM admins;
INSERT INTO guests
(guest_name, phone, email, address, id_proof, id_number)
VALUES
('Rahul Sharma', '9876543210', 'rahul@gmail.com',
 'Hyderabad', 'Aadhaar', 'DEMO1001'),

('Priya Reddy', '9876543211', 'priya@gmail.com',
 'Vijayawada', 'Aadhaar', 'DEMO1002'),

('Arjun Kumar', '9876543212', 'arjun@gmail.com',
 'Chennai', 'Passport', 'DEMO1003'),

('Sneha Rao', '9876543213', 'sneha@gmail.com',
 'Bengaluru', 'Driving License', 'DEMO1004'),

('Kiran Patel', '9876543214', 'kiran@gmail.com',
 'Mumbai', 'Voter ID', 'DEMO1005');
INSERT INTO rooms
(room_number, type_id, ac_type, price, room_status)
VALUES

('102', 1, 'Non-AC', 1500, 'Available'),
('103', 1, 'AC', 2200, 'Available'),
('104', 1, 'AC', 2000, 'Available'),
('201', 2, 'AC', 4500, 'Available'),
('202', 2, 'AC', 5000, 'Available'),
('203', 2, 'AC', 4800, 'Available'),
('204', 2, 'AC', 5500, 'Available'),
('301', 1, 'Non-AC', 1600, 'Available'),
('302', 1, 'AC', 2500, 'Available');