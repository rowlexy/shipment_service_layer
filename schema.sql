CREATE TABLE shipments (
    load_id VARCHAR(6),
    customer_id VARCHAR(7) NOT NULL,
    origin TEXT NOT NULL,
    destination TEXT NOT NULL,
    weight INTEGER NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'Ordered',

    CONSTRAINT check_load_id_length
        CHECK (CHAR_LENGTH(load_id) = 6),
    
    CONSTRAINT check_customer_id_length
        CHECK (CHAR_LENGTH(customer_id) = 7),
    
    CONSTRAINT origin_char_length
        CHECK (CHAR_LENGTH(origin) >=2),

    CONSTRAINT destination_char_length
        CHECK (CHAR_LENGTH(destination) >=2),
    CONSTRAINT check_weight
        CHECK (weight > 0),

    CONSTRAINT permitted_status
        CHECK (status IN ('Ordered', 'Tendered', 'Booked', 'Loading', 'Picked Up', 'Unloading', 'Delivered', 'Cancelled')),
    
    CONSTRAINT pk_shipments
    PRIMARY KEY (load_id)
);