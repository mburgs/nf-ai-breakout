
CREATE TABLE IF NOT EXISTS patients (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255),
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
    status VARCHAR(50) DEFAULT 'scheduled',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO patients (id, name, email) VALUES 
    (1, 'Test Patient', 'test@example.com'),
    (2, 'John Doe', 'john@example.com'),
    (3, 'Jane Smith', 'jane@example.com'),
    (123, 'Test Patient 123', 'test123@example.com')
ON CONFLICT (id) DO NOTHING;

INSERT INTO providers (id, name, specialty, status) VALUES 
    (1, 'Dr. Smith', 'Cardiology', 'active'),
    (2, 'Dr. Jones', 'Neurology', 'active'),
    (456, 'Dr. Test Provider', 'General', 'active')
ON CONFLICT (id) DO NOTHING;
