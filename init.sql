-- Database initialization script for telehealth application

-- Create patients table
CREATE TABLE IF NOT EXISTS patients (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE,
    phone VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create providers table
CREATE TABLE IF NOT EXISTS providers (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    specialty VARCHAR(100),
    email VARCHAR(255) UNIQUE,
    phone VARCHAR(20),
    status VARCHAR(20) DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create appointments table
CREATE TABLE IF NOT EXISTS appointments (
    id SERIAL PRIMARY KEY,
    patient_id INTEGER REFERENCES patients(id),
    provider_id INTEGER REFERENCES providers(id),
    scheduled_at TIMESTAMP NOT NULL,
    status VARCHAR(20) DEFAULT 'scheduled',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert sample data
INSERT INTO patients (name, email, phone) VALUES
    ('John Doe', 'john.doe@example.com', '555-0101'),
    ('Jane Smith', 'jane.smith@example.com', '555-0102'),
    ('Bob Johnson', 'bob.johnson@example.com', '555-0103'),
    ('Alice Brown', 'alice.brown@example.com', '555-0104'),
    ('Charlie Wilson', 'charlie.wilson@example.com', '555-0105')
ON CONFLICT (email) DO NOTHING;

INSERT INTO providers (name, specialty, email, phone) VALUES
    ('Dr. Sarah Connor', 'Cardiology', 'sarah.connor@hospital.com', '555-0201'),
    ('Dr. Michael Scott', 'General Practice', 'michael.scott@hospital.com', '555-0202'),
    ('Dr. Emily Davis', 'Dermatology', 'emily.davis@hospital.com', '555-0203'),
    ('Dr. James Wilson', 'Neurology', 'james.wilson@hospital.com', '555-0204'),
    ('Dr. Lisa Park', 'Pediatrics', 'lisa.park@hospital.com', '555-0205')
ON CONFLICT (email) DO NOTHING;

INSERT INTO appointments (patient_id, provider_id, scheduled_at) VALUES
    (1, 1, '2025-01-15 10:00:00'),
    (2, 2, '2025-01-15 11:00:00'),
    (3, 3, '2025-01-16 09:00:00'),
    (4, 4, '2025-01-16 14:00:00'),
    (5, 5, '2025-01-17 15:00:00'),
    (1, 2, '2025-01-18 10:30:00'),
    (2, 3, '2025-01-19 13:00:00')
ON CONFLICT DO NOTHING;
