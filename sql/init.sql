-- MySQL 版建表 + 灌题（切 MySQL 时执行本文件）
-- 用法：mysql -uroot -p < init.sql
CREATE DATABASE IF NOT EXISTS tutor DEFAULT CHARACTER SET utf8mb4;
USE tutor;

CREATE TABLE IF NOT EXISTS question_bank (
    id       BIGINT AUTO_INCREMENT PRIMARY KEY,
    title    VARCHAR(255) NOT NULL,
    topic    VARCHAR(64),
    answer   TEXT,
    analysis TEXT,
    hot      INT DEFAULT 0,
    KEY idx_title (title),
    KEY idx_topic (topic)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

INSERT INTO question_bank (title, topic, answer, analysis, hot) VALUES
('TCP 三次握手的过程', '计算机网络', 'SYN -> SYN+ACK -> ACK，三次握手是为了确认双方收发能力正常。', '第一次：客户端发 SYN；第二次：服务端回 SYN+ACK；第三次：客户端发 ACK。两次握手无法防止已失效连接请求的重复。', 20),
('进程与线程的区别', '操作系统', '进程是资源分配的基本单位，线程是 CPU 调度的基本单位；同一进程内线程共享地址空间。', '进程间资源隔离、切换开销大；线程共享堆/全局变量、切换开销小，但需注意同步与竞态。', 15),
('HTTP 与 HTTPS 的区别', '计算机网络', 'HTTPS = HTTP + TLS，对传输内容加密并做服务器身份认证，默认端口 443。', 'HTTP 明文传输、易被嗅探与篡改；HTTPS 通过证书认证身份 + 对称/非对称加密保证机密性与完整性。', 30),
('什么是死锁及四个必要条件', '操作系统', '死锁是多个进程互相等待对方持有的资源。四条件：互斥、占有且等待、不可剥夺、循环等待。', '破坏任一条件即可预防死锁，如按顺序加锁破坏循环等待。', 8);
