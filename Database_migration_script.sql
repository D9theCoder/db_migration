START TRANSACTION;
INSERT INTO `users` (id, username, email, password, created_at, updated_at)
SELECT id, username, username, userpass, tgl_input, tgl_input
FROM `database_old_sss`.`master_user`;
INSERT INTO `profiles` (user_id, name, address, birth_date, phone_number, created_at, updated_at)
SELECT
    mu.id,
    a.nama,
    a.alamat,
    a.tgl_lahir,
    a.no_hp,
    a.tgl_input,
    a.tgl_update
FROM `database_old_sss`.`admin` a
JOIN `database_old_sss`.`master_user` mu ON a.id_user = mu.id;
INSERT INTO `profiles` (user_id, name, address, birth_date, phone_number, created_at, updated_at)
SELECT
    mu.id,
    c.nama,
    c.alamat,
    c.tgl_lahir,
    c.no_hp,
    c.tgl_input,
    c.tgl_update
FROM `database_old_sss`.`coach` c
JOIN `database_old_sss`.`master_user` mu ON c.id_user = mu.id;
INSERT INTO `profiles` (user_id, name, address, birth_date, phone_number, additional_info, created_at, updated_at)
SELECT
    mu.id,
    s.nama,
    IFNULL(s.alamat, '-') AS address,
    IF(s.tgl_lahir IS NULL OR s.tgl_lahir < '1900-01-01', '1900-01-01', s.tgl_lahir) AS birth_date,
    s.no_hp,
    JSON_OBJECT(
        'school', IFNULL(s.asal_sekolah, ''),
        'language', '',
        'instagram', IFNULL(s.ig, ''),
        'reference', IFNULL(s.referensi, ''),
        'parent_phone', ''
    ) AS additional_info,
    s.tgl_input,
    s.tgl_input
FROM `database_old_sss`.`siswa` s
JOIN `database_old_sss`.`master_user` mu ON s.id_user = mu.id;
INSERT INTO `profiles`
(
    user_id,
    name,
    address,
    birth_date,
    phone_number,
    additional_info,
    created_at,
    updated_at,
    deleted_at
)
SELECT
    u.id,
    u.username,
    'Placeholder address',
    '1900-01-01',
    '000000000000',
    NULL,
    NOW(),
    NOW(),
    NULL
FROM
    `users` u
LEFT JOIN
    `profiles` p ON u.id = p.user_id
WHERE
    p.user_id IS NULL;
UPDATE `users` SET `password` = '$2y$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi';
INSERT INTO `model_has_roles` (role_id, model_type, model_id)
SELECT
    CASE mu.id_grup_user
        WHEN 1 THEN 2
        WHEN 2 THEN 5
        WHEN 3 THEN 3
        WHEN 4 THEN 4
        WHEN 5 THEN 1
    END,
    'App\\Models\\User',
    mu.id
FROM
    `database_old_sss`.`master_user` mu
WHERE
    mu.id_grup_user IN (1, 2, 3, 4, 5);
INSERT INTO `branch_user` (branch_id, user_id)
SELECT DISTINCT
    CASE cu.id_cabang
        WHEN 6 THEN 1
        WHEN 12 THEN 2
        WHEN 7 THEN 3
        WHEN 10 THEN 4
        WHEN 8 THEN 5
        WHEN 9 THEN 6
    END,
    cu.id_user
FROM `database_old_sss`.`cabang_user` AS cu
JOIN `users` AS u ON cu.id_user = u.id
WHERE cu.id_cabang IN (6, 12, 7, 10, 8, 9);
INSERT IGNORE INTO `branch_user` (branch_id, user_id)
SELECT DISTINCT
    CASE cs.id_cabang
        WHEN 6 THEN 1
        WHEN 12 THEN 2
        WHEN 7 THEN 3
        WHEN 10 THEN 4
        WHEN 8 THEN 5
        WHEN 9 THEN 6
    END,
    s.id_user
FROM `database_old_sss`.`cabang_siswa` AS cs
JOIN `database_old_sss`.`siswa` AS s ON cs.id_siswa = s.id
JOIN `users` AS u ON s.id_user = u.id
WHERE cs.id_cabang IN (6, 12, 7, 10, 8, 9);
INSERT IGNORE INTO `branch_user` (branch_id, user_id)
SELECT DISTINCT
    CASE cc.id_cabang
        WHEN 6 THEN 1
        WHEN 12 THEN 2
        WHEN 7 THEN 3
        WHEN 10 THEN 4
        WHEN 8 THEN 5
        WHEN 9 THEN 6
    END,
    c.id_user
FROM `database_old_sss`.`cabang_coach` AS cc
JOIN `database_old_sss`.`coach` AS c ON cc.id_coach = c.id
JOIN `users` AS u ON c.id_user = u.id
WHERE cc.id_cabang IN (6, 12, 7, 10, 8, 9);
INSERT INTO `transactions` (id, title, amount, transact_at, type, created_at, updated_at)
SELECT 
    id, 
    LEFT(deskripsi, 100),
    jumlah, 
    IF(tanggal < '1900-01-01' OR tanggal IS NULL, '1900-01-01', tanggal), 
    'income',
    tgl_input, 
    tgl_input
FROM `database_old_sss`.`pembayaran`;
INSERT INTO `student_payments` (student_id, transaction_id, created_at, updated_at)
SELECT p.id_siswa, p.id, p.tgl_input, p.tgl_input
FROM `database_old_sss`.`pembayaran` AS p
JOIN `users` AS u ON p.id_siswa = u.id;
INSERT INTO `candidates`
(
    `id`,
    `branch_id`,
    `name`,
    `date_of_birth`,
    `reference`,
    `language`,
    `phone_number`,
    `status`,
    `created_at`,
    `updated_at`
)
SELECT
    cs.id,
    CASE cs.id_cabang
        WHEN 6 THEN 1
        WHEN 12 THEN 2
        WHEN 7 THEN 3
        WHEN 10 THEN 4
        WHEN 8 THEN 5
        WHEN 9 THEN 6
        ELSE NULL
    END,
    cs.nama,
    DATE_SUB(CURDATE(), INTERVAL cs.usia YEAR),
    cs.referensi,
    cs.bahasa,
    cs.no_hp,
    LOWER(cs.status),
    cs.tgl_input,
    cs.tgl_input
FROM
    `database_old_sss`.`calon_siswa` AS cs;
INSERT INTO events (
    name,
    description,
    fee,
    start_at,
    end_at,
    status,
    user_id,
    branch_id,
    created_at,
    updated_at
)
SELECT 
    LEFT(e.deskripsi, 100) AS name,
    '---' AS description,
    COALESCE(e.jumlah, 0.00) AS fee,
    CONCAT(DATE(e.tanggal), ' 12:00:00') AS start_at,
    CONCAT(DATE(e.tanggal), ' 18:00:00') AS end_at,
    CASE 
        WHEN e.status = 'Waiting Approval' THEN 'pending approval'
        WHEN e.status = 'Approve' THEN 'approved'
        WHEN e.status = 'Rejected' THEN 'rejected'
        ELSE 'pending approval'
    END AS status,
    c.id_user AS user_id,
    COALESCE(
        (SELECT bu.branch_id 
         FROM branch_user bu 
         WHERE bu.user_id = c.id_user
         LIMIT 1), 
        1
    ) AS branch_id,
    e.tgl_input AS created_at,
    e.tgl_input AS updated_at
FROM `database_old_sss`.`event` e
JOIN `database_old_sss`.`coach` c ON e.id_coach = c.id
WHERE c.id_user IS NOT NULL;
INSERT INTO schedules (
    start_at,
    end_at,
    google_event_id,
    type,
    reference_type,
    reference_id,
    user_id,
    created_at,
    updated_at
)
SELECT 
    ev.start_at,
    ev.end_at,
    NULL AS google_event_id,
    'event' AS type,
    'App\\Models\\Event' AS reference_type,
    ev.id AS reference_id,
    ev.user_id,
    ev.created_at,
    ev.updated_at
FROM events ev
WHERE ev.id IN (
    SELECT DISTINCT new_ev.id 
    FROM events new_ev
    JOIN `database_old_sss`.`event` old_e ON LEFT(old_e.deskripsi, 100) = new_ev.name
    AND DATE(new_ev.start_at) = DATE(old_e.tanggal)
);
INSERT IGNORE INTO coach_salary_fee_categories (
    coach_id,
    category,
    type,
    fee_amount,
    description,
    is_active,
    created_at,
    updated_at
)
SELECT 
    c.id_user AS coach_id,
    CASE k.id_grup
        WHEN 6 THEN 'group'
        WHEN 7 THEN 'trial'
        WHEN 8 THEN 'training'
        WHEN 11 THEN 'trial'
        WHEN 13 THEN 'group'
        WHEN 14 THEN 'ekskul'
        WHEN 16 THEN 'membership'
        WHEN 18 THEN 'private'
        WHEN 20 THEN 'private'
        WHEN 22 THEN 'ekskul'
        WHEN 23 THEN 'live'
        ELSE 'other'
    END AS category,
    CASE k.id_grup
        WHEN 6 THEN 'onsite'
        WHEN 7 THEN 'online'
        WHEN 8 THEN 'onsite'
        WHEN 11 THEN 'onsite'
        WHEN 13 THEN 'online'
        WHEN 14 THEN 'onsite'
        WHEN 16 THEN 'onsite'
        WHEN 18 THEN 'online'
        WHEN 20 THEN 'onsite'
        WHEN 22 THEN 'online'
        WHEN 23 THEN 'online'
        ELSE 'onsite'
    END AS type,
    CAST(REPLACE(k.fee, ',', '') AS DECIMAL(10,2)) AS fee_amount,
    k.nama AS description,
    1 AS is_active,
    k.tgl_input AS created_at,
    k.tgl_input AS updated_at
FROM `database_old_sss`.`kategori` k
JOIN `database_old_sss`.`coach` c ON k.id_coach = c.id
WHERE c.id_user IS NOT NULL;
INSERT INTO courses (
    name,
    branch_id,
    coach_id,
    category,
    type,
    start_date,
    end_date,
    time,
    timezone,
    duration,
    total_meeting,
    repeat_type,
    assessment_date,
    created_at,
    updated_at
)
SELECT 
    j.nama_kelas AS name,
    COALESCE(
        (SELECT bu.branch_id 
         FROM branch_user bu 
         WHERE bu.user_id = MIN(c.id_user)
         LIMIT 1), 
        1
    ) AS branch_id,
    MIN(c.id_user) AS coach_id,
    (CASE MIN(j.id_grup)
        WHEN 6 THEN 'group'
        WHEN 7 THEN 'trial'
        WHEN 8 THEN 'training'
        WHEN 11 THEN 'trial'
        WHEN 13 THEN 'group'
        WHEN 14 THEN 'ekskul'
        WHEN 16 THEN 'membership'
        WHEN 18 THEN 'private'
        WHEN 20 THEN 'private'
        WHEN 22 THEN 'ekskul'
        WHEN 23 THEN 'live'
        ELSE 'general'
    END) AS category,
    (CASE 
        WHEN MIN(j.link) IS NOT NULL AND MIN(j.link) != '' THEN 'Online'
        ELSE 'Onsite'
    END) AS type,
    DATE(MIN(j.tgl_mulai)) AS start_date,
    DATE(MAX(j.tgl_selesai)) AS end_date,
    MIN(j.jam_mulai) AS time,
    'Asia/Jakarta' AS timezone,
    60 AS duration,
        CAST(CASE 
        WHEN MIN(j.jumlah_pertemuan) = '' OR MIN(j.jumlah_pertemuan) IS NULL THEN '1'
        ELSE MIN(j.jumlah_pertemuan)
    END AS UNSIGNED) AS total_meeting,
    '1' AS repeat_type,
    COALESCE(MIN(j.tgl_assessment), DATE(MAX(j.tgl_selesai))) AS assessment_date,
    IF(MIN(j.tgl_input) < '1900-01-01' OR MIN(j.tgl_input) IS NULL, '2025-08-01', MIN(j.tgl_input)) AS created_at,
    IF(MIN(j.tgl_input) < '1900-01-01' OR MIN(j.tgl_input) IS NULL, '2025-08-01', MIN(j.tgl_input)) AS updated_at
FROM `database_old_sss`.`jadwal` j
JOIN `database_old_sss`.`coach` c ON j.id_coach = c.id
WHERE c.id_user IS NOT NULL
GROUP BY j.kode, j.nama_kelas;
INSERT INTO course_student (course_id, student_id)
SELECT DISTINCT
    co.id AS course_id,
    s.id_user AS student_id
FROM `database_old_sss`.`jadwal` j
JOIN `database_old_sss`.`coach` c ON j.id_coach = c.id
JOIN `database_old_sss`.`siswa` s ON j.id_siswa = s.id
JOIN courses co ON co.name = j.nama_kelas 
    AND co.coach_id = c.id_user
WHERE c.id_user IS NOT NULL 
    AND s.id_user IS NOT NULL;
UPDATE `database_old_sss`.`jadwal` 
SET tgl_mulai = REPLACE(tgl_mulai, '0224-03-23', '2024-03-23') 
WHERE id = 46;
INSERT INTO schedules (
    start_at,
    end_at,
    google_event_id,
    type,
    reference_type,
    reference_id,
    user_id,
    created_at,
    updated_at
)
SELECT DISTINCT
    CONCAT(DATE(j.tgl_mulai), ' ', TIME(j.jam_mulai)) AS start_at,
    DATE_ADD(CONCAT(DATE(j.tgl_mulai), ' ', TIME(j.jam_mulai)), INTERVAL 1 HOUR) AS end_at,
    NULL AS google_event_id,
    'course' AS type,
    'App\\Models\\Course' AS reference_type,
    co.id AS reference_id,
    co.coach_id AS user_id,
    '2025-08-01 12:00:00' AS created_at,
    '2025-08-01 12:00:00' AS updated_at
FROM `database_old_sss`.`jadwal` j
JOIN `database_old_sss`.`coach` c ON j.id_coach = c.id
JOIN courses co ON co.name = j.nama_kelas 
    AND co.coach_id = c.id_user
WHERE c.id_user IS NOT NULL
GROUP BY co.id, co.coach_id, j.tgl_mulai, j.jam_mulai;
SET SESSION group_concat_max_len = 1000000;
INSERT INTO course_attendances (
    course_id,
    coach_id,
    session_name,
    is_completed,
    course_feedback,
    schedule_id,
    created_at,
    updated_at
)
SELECT DISTINCT
    co.id AS course_id,
    co.coach_id,
    CONCAT('Session for ', co.name) AS session_name,
    CASE 
        WHEN MIN(CAST(COALESCE(j.sisa_pertemuan, j.jumlah_pertemuan) AS UNSIGNED)) = 0 THEN 1
        ELSE 0
    END AS is_completed,
    GROUP_CONCAT(DISTINCT j.feedback SEPARATOR '; ') AS course_feedback,
    sch.id AS schedule_id,
    '2025-08-01 12:00:00' AS created_at,
    '2025-08-01 12:00:00' AS updated_at
FROM `database_old_sss`.`jadwal` j
JOIN `database_old_sss`.`coach` c ON j.id_coach = c.id
JOIN courses co ON co.name = j.nama_kelas 
    AND co.coach_id = c.id_user
JOIN schedules sch ON sch.reference_id = co.id 
    AND sch.reference_type = 'App\\Models\\Course'
    AND DATE(sch.start_at) = DATE(j.tgl_mulai)
    AND TIME(sch.start_at) = TIME(j.jam_mulai)
WHERE c.id_user IS NOT NULL
GROUP BY co.id, co.coach_id, co.name, sch.id;
INSERT INTO course_attendance_student (
    course_attendance_id,
    student_id,
    is_present,
    feedback,
    improvement,
    score
)
SELECT 
    ca.id AS course_attendance_id,
    s.id_user AS student_id,
    MAX(CASE 
        WHEN m.attendance = 'Hadir' THEN 1
        ELSE 0
    END) AS is_present,
    MAX(j.feedback) AS feedback,
    MAX(j.improvement) AS improvement,
    MAX(CASE 
        WHEN m.grade IS NOT NULL AND m.grade != '' THEN CAST(CEIL(m.grade) AS UNSIGNED)
        ELSE NULL
    END) AS score
FROM `database_old_sss`.`jadwal` j
JOIN `database_old_sss`.`coach` c ON j.id_coach = c.id
JOIN `database_old_sss`.`siswa` s ON j.id_siswa = s.id
JOIN `database_old_sss`.`monitoring` m ON m.id_jadwal = j.id AND m.id_siswa = s.id
JOIN courses co ON co.name = j.nama_kelas 
    AND co.coach_id = c.id_user
JOIN course_attendances ca ON ca.course_id = co.id
WHERE c.id_user IS NOT NULL 
    AND s.id_user IS NOT NULL
GROUP BY ca.id, s.id_user;
COMMIT;