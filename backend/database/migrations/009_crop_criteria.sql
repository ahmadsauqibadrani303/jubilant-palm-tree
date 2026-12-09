-- 009_crop_criteria.sql
-- Dynamic Knowledge Base for Crop Suitability Criteria & 2-Way AI-User Interactions

CREATE TABLE IF NOT EXISTS crop_criteria (
    id SERIAL PRIMARY KEY,
    crop_key VARCHAR(64) UNIQUE NOT NULL,
    crop_label VARCHAR(128) NOT NULL,
    ph_s1_min DOUBLE PRECISION,
    ph_s1_max DOUBLE PRECISION,
    ph_s2_min DOUBLE PRECISION,
    ph_s2_max DOUBLE PRECISION,
    ph_s3_min DOUBLE PRECISION,
    ph_s3_max DOUBLE PRECISION,
    n_s1_min DOUBLE PRECISION,
    n_s2_min DOUBLE PRECISION,
    n_s3_min DOUBLE PRECISION,
    p_s1_min DOUBLE PRECISION,
    p_s2_min DOUBLE PRECISION,
    p_s3_min DOUBLE PRECISION,
    k_s1_min DOUBLE PRECISION,
    k_s2_min DOUBLE PRECISION,
    k_s3_min DOUBLE PRECISION,
    source_reference VARCHAR(255) NOT NULL DEFAULT 'Input Pengguna / Pakar',
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_by_user_id INTEGER REFERENCES users(id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS crop_interactions (
    id SERIAL PRIMARY KEY,
    area_id INTEGER NOT NULL,
    user_id INTEGER REFERENCES users(id),
    crop_key VARCHAR(64) NOT NULL,
    crop_label VARCHAR(128) NOT NULL,
    suitability_class VARCHAR(8) NOT NULL,
    limiting_factors VARCHAR(255) NOT NULL DEFAULT '',
    user_note TEXT,
    ai_response TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_crop_interactions_area_id ON crop_interactions(area_id);

INSERT INTO crop_criteria (
    crop_key, crop_label,
    ph_s1_min, ph_s1_max, ph_s2_min, ph_s2_max, ph_s3_min, ph_s3_max,
    n_s1_min, n_s2_min, n_s3_min,
    p_s1_min, p_s2_min, p_s3_min,
    k_s1_min, k_s2_min, k_s3_min,
    source_reference
) VALUES
(
    'jagung', 'Jagung',
    6.0, 7.0, 5.5, 6.0, 5.0, 5.5,
    4.0, 3.0, 2.0,
    15.0, 8.0, 5.0,
    200.0, 100.0, 50.0,
    'Disertasi Djadja Subardja Sutaatmadja (IPB, 2005)'
),
(
    'kacang_tanah', 'Kacang Tanah',
    6.0, 7.0, 5.5, 6.0, 5.0, 5.5,
    4.5, 3.5, 2.5,
    16.0, 8.0, 6.0,
    250.0, 120.0, 70.0,
    'Disertasi Djadja Subardja Sutaatmadja (IPB, 2005)'
),
(
    'kakao', 'Kakao',
    6.0, 7.0, 5.0, 6.0, 4.0, 5.0,
    3.0, 2.0, 1.0,
    12.0, 7.0, 5.0,
    200.0, 100.0, 60.0,
    'Skripsi Lina Febriyanti (IPB, 2018)'
)
ON CONFLICT (crop_key) DO NOTHING;
