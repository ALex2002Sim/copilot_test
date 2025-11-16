-- init.sql
CREATE TABLE IF NOT EXISTS employees (
    id SERIAL PRIMARY KEY,
    tg_id BIGINT NOT NULL,
    username VARCHAR(100) NOT NULL
);

CREATE TABLE IF NOT EXISTS clients (
    id TEXT PRIMARY KEY,
    FIO VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS departure_information (
    id INTEGER PRIMARY KEY,
    id_client TEXT REFERENCES clients(id) ON DELETE SET NULL,
    purpose VARCHAR(50) CHECK (purpose IN ('Урегулирование ПЗ', 'Осмотр места ведения бизнеса', 'Осмотр залога')) NULL,
    business_address TEXT,
    client_address TEXT,
    client_phone_number VARCHAR(30),
    information_loan_agreement TEXT,
    problematic_criteria TEXT,
    availability_agreement_r_m VARCHAR(5) CHECK (availability_agreement_r_m IN ('Да', 'Нет')) NULL,
    availability_deposit VARCHAR(5) CHECK (availability_deposit IN ('Да', 'Нет')) NULL,
    deposit_things JSON,
    deposit_price INTEGER,
    date_making TIMESTAMPTZ
);

INSERT INTO employees (tg_id, username)
VALUES 
    (523129437, 'Симаков Александр'),
    (2062342619, 'Максим'),
    (1466090390, 'Вячеслав'),
    (243416111, 'Игорь Шик'),
    (346077732, 'Иван Акинин'),
    (548784038, 'Пират Харло'),
    (1118943996, 'Алёна Симакова');