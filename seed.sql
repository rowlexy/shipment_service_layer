INSERT INTO shipments (load_id, customer_id, origin, destination, weight, status)
VALUES 
('SHP001', 'CUST001', 'Warsaw', 'Berlin', 12000, 'Ordered'),
('SHP002', 'CUST002', 'Warsaw', 'Prague', 8500, 'Booked'),
('SHP003', 'CUST001', 'Poznan', 'Hamburg', 15000, 'Delivered'),
('SHP004', 'CUST003', 'Vilnius', 'Berlin', 22000, 'Cancelled'),
('SHP005', 'CUST002', 'Berlin', 'Munich', 18000, 'Ordered');

INSERT INTO shipments (load_id, customer_id, origin, destination, weight)
VALUES
('SHP006', 'CUST004', 'Leicester', 'Middleton', 1500);