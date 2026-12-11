-- H2 内嵌库建表（MySQL 版见 ../../sql/init.sql）
CREATE TABLE IF NOT EXISTS question_bank (
    id       BIGINT AUTO_INCREMENT PRIMARY KEY,
    title    VARCHAR(255) NOT NULL,
    topic    VARCHAR(64),
    answer   TEXT,
    analysis TEXT,
    hot      INT DEFAULT 0
);
