CREATE TABLE IF NOT EXISTS patients (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255),
    phone VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS providers (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    specialty VARCHAR(255),
    status VARCHAR(50) DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS appointments (
    id SERIAL PRIMARY KEY,
    patient_id INTEGER REFERENCES patients(id),
    provider_id INTEGER REFERENCES providers(id),
    scheduled_at TIMESTAMP NOT NULL,
    start_time TIMESTAMP,
    end_time TIMESTAMP,
    status VARCHAR(50) DEFAULT 'scheduled',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO patients (id, name, email) VALUES 
    (1, 'Test Patient 1', 'patient1@test.com'),
    (2, 'Test Patient 2', 'patient2@test.com'),
    (123, 'Test Patient 123', 'patient123@test.com')
ON CONFLICT DO NOTHING;

INSERT INTO providers (id, name, specialty, status) VALUES 
    (1, 'Dr. Smith', 'General Practice', 'active'),
    (2, 'Dr. Jones', 'Cardiology', 'active'),
    (456, 'Dr. Provider 456', 'Testing', 'active')
ON CONFLICT DO NOTHING;
