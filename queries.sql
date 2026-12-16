-- ====================================================================
-- SMART BUS TICKET RESERVATION SYSTEM
-- COMPLETE SQL QUERY INVENTORY
-- ====================================================================

-- ====================================================================
-- ## AUTHENTICATION & USERS
-- ====================================================================

-- Module: Authentication & Users
-- File: user_repository.py
-- Function: find_user_by_username
SELECT userid, usertypeid, name, email,
       username, password, status, createdat
FROM   users
WHERE  username = %s
LIMIT  1;

-- Module: Authentication & Users
-- File: user_repository.py
-- Function: find_user_by_email
SELECT userid, usertypeid, name, email,
       username, password, status, createdat
FROM   users
WHERE  email = %s
LIMIT  1;

-- Module: Authentication & Users
-- File: user_repository.py
-- Function: get_user_by_id
SELECT userid, usertypeid, name, email, username, password, 
       status, createdat, phone, dob, gender, address
FROM users
WHERE userid = %s
LIMIT 1;

-- Module: Authentication & Users
-- File: user_repository.py
-- Function: create_user
INSERT INTO users (usertypeid, name, email, username, password, status, createdat)
VALUES (%s, %s, %s, %s, %s, %s, NOW())
RETURNING userid;

-- Module: Authentication & Users
-- File: user_repository.py
-- Function: update_user_profile (with password)
UPDATE users 
SET name = %s, email = %s, username = %s, 
    phone = %s, dob = %s, gender = %s, address = %s, password = %s
WHERE userid = %s;

-- Module: Authentication & Users
-- File: user_repository.py
-- Function: update_user_profile (without password)
UPDATE users 
SET name = %s, email = %s, username = %s, 
    phone = %s, dob = %s, gender = %s, address = %s
WHERE userid = %s;


-- ====================================================================
-- ## PASSENGERS
-- ====================================================================

-- Module: Passengers
-- File: passenger_repository.py
-- Function: _ensure_passenger_schema
ALTER TABLE passenger ADD COLUMN IF NOT EXISTS name VARCHAR(100);
ALTER TABLE passenger ADD COLUMN IF NOT EXISTS phone VARCHAR(25);
CREATE TABLE IF NOT EXISTS booking_passenger (
    bookingid BIGINT REFERENCES booking(booking_id) ON DELETE CASCADE,
    passengerid BIGINT REFERENCES passenger(passenger_id) ON DELETE CASCADE,
    PRIMARY KEY (bookingid, passengerid)
);

-- Module: Passengers
-- File: passenger_repository.py
-- Function: create_passenger (check duplicate)
SELECT passenger_id FROM passenger WHERE cnic = %s AND userid = %s LIMIT 1;

-- Module: Passengers
-- File: passenger_repository.py
-- Function: create_passenger (update existing)
UPDATE passenger SET gender=%s, email=%s, name=%s, phone=%s WHERE passenger_id=%s;

-- Module: Passengers
-- File: passenger_repository.py
-- Function: create_passenger (insert new)
INSERT INTO passenger (userid, cnic, gender, email, dateofbirth, address, name, phone)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
RETURNING passenger_id;


-- ====================================================================
-- ## SEARCH & SCHEDULES
-- ====================================================================

-- Module: Search & Schedules
-- File: search_repository.py
-- Function: search_locations
SELECT DISTINCT location
FROM (
    SELECT source AS location FROM route
    UNION
    SELECT destination AS location FROM route
) AS routes
WHERE location ILIKE %s
ORDER BY location
LIMIT 20;

-- Module: Search & Schedules
-- File: search_repository.py
-- Function: get_route
SELECT route_id, source, destination, distance_km, estimated_time
FROM route
WHERE lower(source) = lower(%s)
  AND lower(destination) = lower(%s)
LIMIT 1;

-- Module: Search & Schedules
-- File: search_repository.py
-- Function: search_available_buses
SELECT
    s.schedule_id, s.travel_date, s.departure_time, s.arrival_time, s.route_id, s.bus_id,
    b.bus_number, b.bus_type, b.total_seats,
    bo.operator_id, bo.operator_name,
    r.source, r.destination, r.distance_km, r.estimated_time
FROM schedule s
JOIN route r ON r.route_id = s.route_id
JOIN bus b ON b.bus_id = s.bus_id
JOIN bus_operator bo ON bo.operator_id = b.operator_id
WHERE lower(r.source) = lower(%s)
  AND lower(r.destination) = lower(%s)
  AND s.travel_date = %s
ORDER BY s.departure_time;

-- Module: Search & Schedules
-- File: search_repository.py
-- Function: get_same_route_schedules_next_days
SELECT
    s.schedule_id, s.travel_date, s.departure_time, s.arrival_time, s.route_id, s.bus_id,
    b.bus_number, b.bus_type, b.total_seats,
    bo.operator_id, bo.operator_name,
    r.source, r.destination, r.distance_km, r.estimated_time
FROM schedule s
JOIN route r ON r.route_id = s.route_id
JOIN bus b ON b.bus_id = s.bus_id
JOIN bus_operator bo ON bo.operator_id = b.operator_id
WHERE lower(r.source) = lower(%s)
  AND lower(r.destination) = lower(%s)
  AND s.travel_date > %s::date
  AND s.travel_date <= (%s::date + (%s * INTERVAL '1 day'))
  AND (%s IS NULL OR s.schedule_id <> %s)
ORDER BY s.travel_date, s.departure_time;

-- Module: Search & Schedules
-- File: search_repository.py
-- Function: get_popular_routes
SELECT
    r.source, r.destination, r.estimated_time,
    COUNT(s.schedule_id) AS schedule_count,
    (r.distance_km * 5) AS starting_fare
FROM route r
JOIN schedule s ON r.route_id = s.route_id
GROUP BY r.route_id, r.source, r.destination, r.estimated_time, r.distance_km
ORDER BY schedule_count DESC
LIMIT %s;

-- Module: Search & Schedules (Dashboard)
-- File: search_repository.py
-- Function: get_system_stats
SELECT COUNT(*) FROM bus;
SELECT COUNT(*) FROM route;
SELECT COUNT(*) FROM booking;
SELECT COUNT(*) FROM users;


-- ====================================================================
-- ## SEAT SELECTION
-- ====================================================================

-- Module: Seat Selection
-- File: seat_repository.py
-- Function: get_bus_seats
SELECT
    st.seat_id, st.seat_number, st.seat_type,
    CASE
        WHEN EXISTS (
            SELECT 1 FROM booking_seat bs JOIN booking bk ON bk.booking_id = bs.bookingid
            WHERE bs.seatid = st.seat_id AND bk.scheduleid = %s
              AND UPPER(bk.bookingstatus) IN ('CONFIRMED', 'MODIFIED', 'COMPLETED')
              AND (%s IS NULL OR bk.booking_id <> %s)
        ) THEN 'Booked'
        WHEN EXISTS (
            SELECT 1 FROM booking_seat bs JOIN booking bk ON bk.booking_id = bs.bookingid
            WHERE bs.seatid = st.seat_id AND bk.scheduleid = %s
              AND UPPER(bk.bookingstatus) = 'PENDING'
              AND (%s IS NULL OR bk.booking_id <> %s)
        ) OR EXISTS (
            SELECT 1 FROM reservation r
            WHERE r.seatid = st.seat_id AND r.scheduleid = %s AND r.status <> 'Cancelled'
        ) THEN 'Pending'
        ELSE 'Available'
    END AS status
FROM seat st
JOIN schedule s ON s.bus_id = st.bus_id
WHERE s.schedule_id = %s
ORDER BY st.seat_number;


-- ====================================================================
-- ## BOOKING MANAGEMENT
-- ====================================================================

-- Module: Booking Management
-- File: booking_repository.py
-- Function: _ensure_booking_passenger_table
CREATE TABLE IF NOT EXISTS booking_passenger (
    bookingid BIGINT REFERENCES booking(booking_id) ON DELETE CASCADE,
    passengerid BIGINT REFERENCES passenger(passenger_id) ON DELETE CASCADE,
    PRIMARY KEY (bookingid, passengerid)
);

-- Module: Booking Management
-- File: booking_repository.py
-- Function: create_booking
INSERT INTO booking (userid, scheduleid, discountid, fare, finalamount, bookingstatus, paymentstatus)
VALUES (%s, %s, %s, %s, %s, %s, %s)
RETURNING booking_id;

-- Module: Booking Management
-- File: booking_repository.py
-- Function: create_booking_seat
INSERT INTO booking_seat (bookingid, seatid) VALUES (%s, %s) RETURNING booking_seat_id;

-- Module: Booking Management
-- File: booking_repository.py
-- Function: clear_booking_passengers
DELETE FROM booking_passenger WHERE bookingid = %s;

-- Module: Booking Management
-- File: booking_repository.py
-- Function: link_passenger_to_booking
INSERT INTO booking_passenger (bookingid, passengerid) VALUES (%s, %s) ON CONFLICT DO NOTHING;

-- Module: Booking Management
-- File: booking_repository.py
-- Function: create_booking_history
INSERT INTO booking_history (bookingid, userid, action, olddata, newdata) VALUES (%s, %s, %s, %s, %s);

-- Module: Booking Management
-- File: booking_repository.py
-- Function: update_booking
UPDATE booking SET {updates} WHERE booking_id = %s;

-- Module: Booking Management
-- File: booking_repository.py
-- Function: get_bookings_by_user
SELECT b.booking_id, b.bookingdate, b.bookingstatus, b.paymentstatus, b.fare, b.finalamount,
       s.schedule_id, s.travel_date, s.departure_time, s.arrival_time,
       bo.operator_name, bus.bus_number, bus.bus_type, r.source, r.destination,
       COALESCE(string_agg(st.seat_number, ', ' ORDER BY st.seat_number), '') AS seat_numbers
FROM booking b
JOIN schedule s ON s.schedule_id = b.scheduleid
JOIN bus ON bus.bus_id = s.bus_id
JOIN bus_operator bo ON bo.operator_id = bus.operator_id
JOIN route r ON r.route_id = s.route_id
LEFT JOIN booking_seat bs ON bs.bookingid = b.booking_id
LEFT JOIN seat st ON st.seat_id = bs.seatid
WHERE b.userid = %s
GROUP BY b.booking_id, s.schedule_id, bo.operator_name, bus.bus_number, bus.bus_type, r.source, r.destination
ORDER BY b.bookingdate DESC;

-- Module: Booking Management
-- File: booking_repository.py
-- Function: get_booking
SELECT
    b.booking_id, b.userid, b.bookingdate, b.bookingstatus, b.paymentstatus, b.fare, b.finalamount,
    s.schedule_id, s.travel_date, s.departure_time, s.arrival_time,
    bo.operator_name, bus.bus_number, bus.bus_type, r.source, r.destination,
    COALESCE((SELECT string_agg(st.seat_number, ', ' ORDER BY st.seat_number) FROM booking_seat bs JOIN seat st ON st.seat_id = bs.seatid WHERE bs.bookingid = b.booking_id), '') AS seat_numbers,
    COALESCE((SELECT string_agg(st.seat_id::text, ', ' ORDER BY st.seat_number) FROM booking_seat bs JOIN seat st ON st.seat_id = bs.seatid WHERE bs.bookingid = b.booking_id), '') AS seat_ids,
    COALESCE((SELECT string_agg(COALESCE(NULLIF(p.name, ''), 'N/A'), ', ' ORDER BY p.passenger_id) FROM booking_passenger bp JOIN passenger p ON p.passenger_id = bp.passengerid WHERE bp.bookingid = b.booking_id), '') AS passenger_names,
    COALESCE((SELECT string_agg(COALESCE(NULLIF(p.cnic, ''), 'N/A'), ', ' ORDER BY p.passenger_id) FROM booking_passenger bp JOIN passenger p ON p.passenger_id = bp.passengerid WHERE bp.bookingid = b.booking_id), '') AS passenger_cnics,
    COALESCE((SELECT string_agg(COALESCE(NULLIF(p.phone, ''), 'N/A'), ', ' ORDER BY p.passenger_id) FROM booking_passenger bp JOIN passenger p ON p.passenger_id = bp.passengerid WHERE bp.bookingid = b.booking_id), '') AS passenger_phones
FROM booking b
JOIN schedule s ON s.schedule_id = b.scheduleid
JOIN bus ON bus.bus_id = s.bus_id
JOIN bus_operator bo ON bo.operator_id = bus.operator_id
JOIN route r ON r.route_id = s.route_id
JOIN users u ON u.userid = b.userid
WHERE b.booking_id = %s LIMIT 1;

-- Module: Booking Management
-- File: booking_repository.py
-- Function: get_booking_passengers
SELECT p.* FROM passenger p
JOIN booking_passenger bp ON p.passenger_id = bp.passengerid
WHERE bp.bookingid = %s;

-- Module: Booking Cancellation
-- File: booking_repository.py
-- Function: cancel_booking
SELECT bookingstatus, paymentstatus, finalamount FROM booking WHERE booking_id = %s AND userid = %s FOR UPDATE;
UPDATE booking SET bookingstatus = 'CANCELLED' WHERE booking_id = %s;
UPDATE reservation r SET status = 'Cancelled' FROM booking_seat bs JOIN booking b ON b.booking_id = bs.bookingid WHERE r.seatid = bs.seatid AND r.scheduleid = b.scheduleid AND bs.bookingid = %s;
INSERT INTO cancellation (bookingid, cancelledby, reason, refundamount, status) VALUES (%s, %s, %s, %s, 'Completed');
INSERT INTO booking_history (bookingid, userid, action, olddata, newdata) VALUES (%s, %s, 'Booking Cancelled', %s, 'CANCELLED');

-- Module: Booking Modification
-- File: booking_repository.py
-- Function: modify_booking
SELECT scheduleid, bookingstatus, paymentstatus, finalamount FROM booking WHERE booking_id = %s AND userid = %s FOR UPDATE;
SELECT seatid FROM booking_seat WHERE bookingid = %s ORDER BY booking_seat_id;
SELECT walletid, balance FROM wallet WHERE userid = %s FOR UPDATE;
UPDATE wallet SET balance = %s, updatedat = NOW() WHERE walletid = %s;
INSERT INTO wallet_transactions (walletid, userid, transaction_type, amount, description, balance_after) VALUES (%s, %s, 'Debit', %s, 'Modification additional payment', %s);
SELECT payment_method_id FROM payment_method WHERE lower(method_name) = 'wallet' LIMIT 1;
INSERT INTO payment (bookingid, paymentmethodid, amount, payment_type, paymentstatus) VALUES (%s, %s, %s, 'Wallet', 'Completed');
DELETE FROM booking_seat WHERE bookingid = %s;
INSERT INTO booking_seat (bookingid, seatid) VALUES (%s, %s);
DELETE FROM booking_passenger WHERE bookingid = %s;
INSERT INTO booking_passenger (bookingid, passengerid) VALUES (%s, %s);
UPDATE booking SET scheduleid = %s, fare = %s, finalamount = %s, bookingstatus = 'MODIFIED', paymentstatus = %s WHERE booking_id = %s;
INSERT INTO modification (bookingid, oldscheduleid, newscheduleid, oldseatid, newseatid, faredifference, modifiedby) VALUES (%s, %s, %s, %s, %s, %s, %s);
INSERT INTO booking_history (bookingid, userid, action, olddata, newdata) VALUES (%s, %s, 'Booking Modified', %s, %s);

-- Module: Passenger Analyzer
-- File: booking_repository.py
-- Function: get_analyzer_bookings, get_recent_modification_count, get_seats_booked_on_date
SELECT b.booking_id, b.bookingstatus, b.bookingdate, s.schedule_id, s.travel_date, s.departure_time, s.arrival_time, r.source, r.destination, c.cancellationdate FROM booking b JOIN schedule s ON s.schedule_id = b.scheduleid JOIN route r ON r.route_id = s.route_id LEFT JOIN cancellation c ON c.bookingid = b.booking_id WHERE b.userid = %s;
SELECT COUNT(*) FROM modification WHERE modifiedby = %s AND modificationdate >= CURRENT_DATE - %s::integer;
SELECT COUNT(bs.seatid) FROM booking_seat bs JOIN booking b ON b.booking_id = bs.bookingid JOIN schedule s ON s.schedule_id = b.scheduleid WHERE b.userid = %s AND s.travel_date = %s AND UPPER(b.bookingstatus) NOT IN ('CANCELLED', 'EXPIRED');


-- ====================================================================
-- ## WALLET & TRANSACTIONS
-- ====================================================================

-- Module: Wallet
-- File: wallet_repository.py
-- Function: get_wallet, create_wallet
SELECT * FROM wallet WHERE userid = %s;
INSERT INTO wallet (userid, balance) VALUES (%s, 0.00) RETURNING *;

-- Module: Wallet
-- File: wallet_repository.py
-- Function: add_transaction
UPDATE wallet SET balance = %s, updatedat = NOW() WHERE walletid = %s;
INSERT INTO wallet_transactions (walletid, userid, transaction_type, amount, description, reference, balance_after) VALUES (%s, %s, %s, %s, %s, %s, %s);

-- Module: Wallet
-- File: wallet_repository.py
-- Function: get_wallet_stats, get_transaction_count, get_transactions_paginated
SELECT SUM(amount) FROM wallet_transactions WHERE userid = %s AND transaction_type = 'Credit';
SELECT SUM(amount) FROM wallet_transactions WHERE userid = %s AND transaction_type = 'Debit';
SELECT * FROM wallet_transactions WHERE userid = %s ORDER BY createdat DESC LIMIT 1;
SELECT COUNT(*) FROM wallet_transactions WHERE userid = %s [AND transaction_type = %s];
SELECT * FROM wallet_transactions WHERE userid = %s [AND transaction_type = %s] ORDER BY createdat DESC LIMIT %s OFFSET %s;


-- ====================================================================
-- ## PAYMENTS
-- ====================================================================

-- Module: Payment
-- File: payment_repository.py
-- Function: get_payment_method_by_name, create_payment
SELECT payment_method_id, method_name FROM payment_method WHERE lower(method_name) = lower(%s) LIMIT 1;
INSERT INTO payment (bookingid, paymentmethodid, amount, payment_type, paymentstatus, transactionid) VALUES (%s, %s, %s, %s, %s, %s) RETURNING payment_id;

-- Module: Payment
-- File: payment_repository.py
-- Function: process_wallet_payment_transaction
SELECT paymentstatus FROM booking WHERE booking_id = %s FOR UPDATE;
SELECT walletid, balance FROM wallet WHERE userid = %s FOR UPDATE;
UPDATE wallet SET balance = %s, updatedat = NOW() WHERE walletid = %s;
INSERT INTO wallet_transactions (walletid, userid, transaction_type, amount, description, reference, balance_after) VALUES (%s, %s, %s, %s, %s, %s, %s);
INSERT INTO payment (bookingid, paymentmethodid, amount, payment_type, paymentstatus, transactionid) VALUES (%s, %s, %s, %s, %s, %s) RETURNING payment_id;
UPDATE booking SET bookingstatus = 'CONFIRMED', paymentstatus = 'Paid' WHERE booking_id = %s;
INSERT INTO booking_history (bookingid, userid, action, olddata, newdata) VALUES (%s, %s, 'Payment Processed', 'Unpaid', %s);


-- ====================================================================
-- ## NOTIFICATIONS
-- ====================================================================

-- Module: Notifications
-- File: notification_repository.py
-- Function: create_notification, fetch_user_notifications, get_notification_counts
INSERT INTO notification (userid, bookingid, message, type, status) VALUES (%s, %s, %s, %s, %s) RETURNING notification_id;
SELECT notification_id, userid, bookingid, message, type, status, createdat FROM notification WHERE userid = %s {filter_sql} ORDER BY createdat DESC LIMIT %s OFFSET %s;
SELECT COUNT(*) as all, COUNT(*) FILTER (WHERE status = 'Unread') as unread, COUNT(*) FILTER (WHERE type = 'booking') as booking, COUNT(*) FILTER (WHERE type IN ('payment', 'wallet')) as payment, COUNT(*) FILTER (WHERE type IN ('system', 'account', 'pdf', 'alert')) as system FROM notification WHERE userid = %s;

-- Module: Notifications
-- File: notification_repository.py
-- Function: mark_notification_read, mark_all_notifications_read
UPDATE notification SET status = 'Read' WHERE notification_id = %s AND userid = %s;
UPDATE notification SET status = 'Read' WHERE userid = %s AND status = 'Unread';

-- Module: Notifications
-- File: notification_repository.py
-- Function: delete_notification, clear_all_notifications, cleanup_old_notifications
DELETE FROM notification WHERE notification_id = %s AND userid = %s;
DELETE FROM notification WHERE userid = %s;
DELETE FROM notification WHERE userid = %s AND createdat < NOW() - INTERVAL '30 days';