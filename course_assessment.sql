/*
 Navicat Premium Dump SQL

 Source Server         : zzn
 Source Server Type    : MySQL
 Source Server Version : 80026 (8.0.26)
 Source Host           : localhost:3306
 Source Schema         : course_assessment

 Target Server Type    : MySQL
 Target Server Version : 80026 (8.0.26)
 File Encoding         : 65001

 Date: 19/01/2026 13:29:40
*/

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ----------------------------
-- Table structure for assessment_items
-- ----------------------------
DROP TABLE IF EXISTS `assessment_items`;
CREATE TABLE `assessment_items`  (
  `id` int NOT NULL AUTO_INCREMENT,
  `course_id` int NOT NULL,
  `name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '考核项名称',
  `weight` float NOT NULL COMMENT '权重(0-100)',
  `type` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '考核类型',
  `max_score` float NULL DEFAULT 100 COMMENT '满分值',
  `target_score` float NULL DEFAULT NULL COMMENT '目标分数',
  `description` text CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL COMMENT '描述',
  `order_num` int NULL DEFAULT 0 COMMENT '排序号',
  `created_at` datetime NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `idx_course`(`course_id` ASC) USING BTREE,
  CONSTRAINT `assessment_items_ibfk_1` FOREIGN KEY (`course_id`) REFERENCES `courses` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 12 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci COMMENT = '考核项目表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of assessment_items
-- ----------------------------
INSERT INTO `assessment_items` VALUES (1, 1, '平时作业', 20, 'homework', 80, 80, NULL, 1, '2026-01-11 20:04:12', '2026-01-16 09:58:45');
INSERT INTO `assessment_items` VALUES (2, 1, '实验报告', 20, 'lab', 100, 75, NULL, 2, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `assessment_items` VALUES (3, 1, '期中考试', 20, 'exam', 100, 70, NULL, 3, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `assessment_items` VALUES (4, 1, '期末考试', 40, 'exam', 100, 70, NULL, 4, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `assessment_items` VALUES (5, 2, '课堂考勤', 10, 'attendance', 100, 90, NULL, 1, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `assessment_items` VALUES (6, 2, '平时作业', 20, 'homework', 100, 80, NULL, 2, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `assessment_items` VALUES (7, 2, '课程设计', 30, 'project', 100, 75, NULL, 3, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `assessment_items` VALUES (8, 2, '期末考试', 40, 'exam', 100, 70, NULL, 4, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `assessment_items` VALUES (9, 3, '代码练习', 30, 'homework', 100, 80, NULL, 1, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `assessment_items` VALUES (10, 3, '项目实战', 40, 'project', 100, 75, NULL, 2, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `assessment_items` VALUES (11, 3, '答辩考核', 30, 'presentation', 100, 70, NULL, 3, '2026-01-11 20:04:12', '2026-01-11 20:04:12');

-- ----------------------------
-- Table structure for assessment_templates
-- ----------------------------
DROP TABLE IF EXISTS `assessment_templates`;
CREATE TABLE `assessment_templates`  (
  `id` int NOT NULL AUTO_INCREMENT,
  `teacher_id` int NOT NULL,
  `name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '模板名称',
  `description` text CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL COMMENT '模板描述',
  `items_config` json NOT NULL COMMENT '考核项配置JSON',
  `created_at` datetime NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `idx_teacher`(`teacher_id` ASC) USING BTREE,
  CONSTRAINT `assessment_templates_ibfk_1` FOREIGN KEY (`teacher_id`) REFERENCES `users` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 3 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci COMMENT = '考核模板表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of assessment_templates
-- ----------------------------
INSERT INTO `assessment_templates` VALUES (1, 1, '标准课程考核模板', '适用于大部分理论课程', '[{\"name\": \"平时作业\", \"type\": \"homework\", \"weight\": 20, \"max_score\": 100}, {\"name\": \"期中考试\", \"type\": \"exam\", \"weight\": 30, \"max_score\": 100}, {\"name\": \"期末考试\", \"type\": \"exam\", \"weight\": 50, \"max_score\": 100}]', '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `assessment_templates` VALUES (2, 1, '实践课程考核模板', '适用于实验、实践类课程', '[{\"name\": \"实验报告\", \"type\": \"lab\", \"weight\": 30, \"max_score\": 100}, {\"name\": \"课程项目\", \"type\": \"project\", \"weight\": 40, \"max_score\": 100}, {\"name\": \"答辩\", \"type\": \"presentation\", \"weight\": 30, \"max_score\": 100}]', '2026-01-11 20:04:12', '2026-01-11 20:04:12');

-- ----------------------------
-- Table structure for attendance_records
-- ----------------------------
DROP TABLE IF EXISTS `attendance_records`;
CREATE TABLE `attendance_records`  (
  `id` int NOT NULL AUTO_INCREMENT,
  `session_id` int NOT NULL,
  `student_id` int NOT NULL,
  `status` enum('present','absent','late','leave') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '出勤状态：出勤/缺勤/迟到/请假',
  `remark` varchar(200) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '备注',
  `created_at` datetime NULL DEFAULT NULL COMMENT '创建时间',
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `session_id`(`session_id` ASC) USING BTREE,
  INDEX `student_id`(`student_id` ASC) USING BTREE,
  INDEX `ix_attendance_records_id`(`id` ASC) USING BTREE,
  CONSTRAINT `attendance_records_ibfk_1` FOREIGN KEY (`session_id`) REFERENCES `attendance_sessions` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT,
  CONSTRAINT `attendance_records_ibfk_2` FOREIGN KEY (`student_id`) REFERENCES `users` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 8 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of attendance_records
-- ----------------------------
INSERT INTO `attendance_records` VALUES (1, 1, 3, 'present', NULL, '2026-01-16 10:06:29');
INSERT INTO `attendance_records` VALUES (2, 1, 4, 'present', NULL, '2026-01-16 10:06:29');
INSERT INTO `attendance_records` VALUES (3, 1, 5, 'present', NULL, '2026-01-16 10:06:29');
INSERT INTO `attendance_records` VALUES (4, 1, 6, 'present', NULL, '2026-01-16 10:06:29');
INSERT INTO `attendance_records` VALUES (5, 1, 7, 'present', NULL, '2026-01-16 10:06:29');
INSERT INTO `attendance_records` VALUES (6, 1, 10, 'present', NULL, '2026-01-16 10:06:29');
INSERT INTO `attendance_records` VALUES (7, 1, 11, 'present', NULL, '2026-01-16 10:06:29');

-- ----------------------------
-- Table structure for attendance_sessions
-- ----------------------------
DROP TABLE IF EXISTS `attendance_sessions`;
CREATE TABLE `attendance_sessions`  (
  `id` int NOT NULL AUTO_INCREMENT,
  `course_id` int NOT NULL,
  `name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '签到名称，如第1次签到',
  `session_time` datetime NOT NULL COMMENT '签到时间',
  `description` text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL COMMENT '描述',
  `created_at` datetime NULL DEFAULT NULL COMMENT '创建时间',
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `course_id`(`course_id` ASC) USING BTREE,
  INDEX `ix_attendance_sessions_id`(`id` ASC) USING BTREE,
  CONSTRAINT `attendance_sessions_ibfk_1` FOREIGN KEY (`course_id`) REFERENCES `courses` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 2 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of attendance_sessions
-- ----------------------------
INSERT INTO `attendance_sessions` VALUES (1, 1, '第1次签到', '2026-01-16 02:06:27', '11', '2026-01-16 10:06:29');

-- ----------------------------
-- Table structure for course_students
-- ----------------------------
DROP TABLE IF EXISTS `course_students`;
CREATE TABLE `course_students`  (
  `id` int NOT NULL AUTO_INCREMENT,
  `course_id` int NOT NULL,
  `student_id` int NOT NULL,
  `enrolled_at` datetime NULL DEFAULT CURRENT_TIMESTAMP COMMENT '加入时间',
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `uk_course_student`(`course_id` ASC, `student_id` ASC) USING BTREE,
  INDEX `idx_student`(`student_id` ASC) USING BTREE,
  CONSTRAINT `course_students_ibfk_1` FOREIGN KEY (`course_id`) REFERENCES `courses` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT,
  CONSTRAINT `course_students_ibfk_2` FOREIGN KEY (`student_id`) REFERENCES `users` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 15 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci COMMENT = '课程-学生关联表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of course_students
-- ----------------------------
INSERT INTO `course_students` VALUES (1, 1, 3, '2026-01-11 20:04:12');
INSERT INTO `course_students` VALUES (2, 1, 4, '2026-01-11 20:04:12');
INSERT INTO `course_students` VALUES (3, 1, 5, '2026-01-11 20:04:12');
INSERT INTO `course_students` VALUES (4, 1, 6, '2026-01-11 20:04:12');
INSERT INTO `course_students` VALUES (5, 1, 7, '2026-01-11 20:04:12');
INSERT INTO `course_students` VALUES (6, 2, 3, '2026-01-11 20:04:12');
INSERT INTO `course_students` VALUES (7, 2, 4, '2026-01-11 20:04:12');
INSERT INTO `course_students` VALUES (8, 2, 5, '2026-01-11 20:04:12');
INSERT INTO `course_students` VALUES (9, 3, 4, '2026-01-11 20:04:12');
INSERT INTO `course_students` VALUES (10, 3, 5, '2026-01-11 20:04:12');
INSERT INTO `course_students` VALUES (11, 3, 6, '2026-01-11 20:04:12');
INSERT INTO `course_students` VALUES (12, 3, 7, '2026-01-11 20:04:12');
INSERT INTO `course_students` VALUES (13, 1, 10, '2026-01-11 21:07:51');
INSERT INTO `course_students` VALUES (14, 1, 11, '2026-01-11 21:07:51');

-- ----------------------------
-- Table structure for courses
-- ----------------------------
DROP TABLE IF EXISTS `courses`;
CREATE TABLE `courses`  (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '课程名称',
  `code` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '课程代码',
  `teacher_id` int NOT NULL COMMENT '教师ID',
  `semester` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '学期',
  `description` text CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL COMMENT '课程描述',
  `credits` int NULL DEFAULT 0 COMMENT '学分',
  `is_archived` tinyint(1) NULL DEFAULT 0 COMMENT '是否归档',
  `created_at` datetime NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `idx_teacher`(`teacher_id` ASC) USING BTREE,
  INDEX `idx_semester`(`semester` ASC) USING BTREE,
  CONSTRAINT `courses_ibfk_1` FOREIGN KEY (`teacher_id`) REFERENCES `users` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 4 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci COMMENT = '课程表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of courses
-- ----------------------------
INSERT INTO `courses` VALUES (1, 'Python程序设计', 'CS101', 1, '2025-2025-1', 'Python编程基础课程', 3, 0, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `courses` VALUES (2, '数据库原理', 'CS102', 1, '2025-2025-1', 'MySQL数据库基础', 4, 0, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `courses` VALUES (3, 'Web开发技术', 'CS103', 2, '2025-2025-1', 'Vue+FastAPI全栈开发', 4, 0, '2026-01-11 20:04:12', '2026-01-11 20:04:12');

-- ----------------------------
-- Table structure for grades
-- ----------------------------
DROP TABLE IF EXISTS `grades`;
CREATE TABLE `grades`  (
  `id` int NOT NULL AUTO_INCREMENT,
  `student_id` int NOT NULL,
  `assessment_item_id` int NOT NULL,
  `score` float NULL DEFAULT NULL COMMENT '成绩分数',
  `remark` text CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL COMMENT '备注',
  `created_at` datetime NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `uk_student_item`(`student_id` ASC, `assessment_item_id` ASC) USING BTREE,
  INDEX `idx_item`(`assessment_item_id` ASC) USING BTREE,
  CONSTRAINT `grades_ibfk_1` FOREIGN KEY (`student_id`) REFERENCES `users` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT,
  CONSTRAINT `grades_ibfk_2` FOREIGN KEY (`assessment_item_id`) REFERENCES `assessment_items` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 33 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci COMMENT = '成绩表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of grades
-- ----------------------------
INSERT INTO `grades` VALUES (1, 3, 1, 85, NULL, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `grades` VALUES (2, 3, 2, 90, NULL, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `grades` VALUES (3, 3, 3, 78, NULL, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `grades` VALUES (4, 3, 4, 82, NULL, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `grades` VALUES (5, 4, 1, 92, NULL, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `grades` VALUES (6, 4, 2, 88, NULL, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `grades` VALUES (7, 4, 3, 85, NULL, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `grades` VALUES (8, 4, 4, 90, NULL, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `grades` VALUES (9, 5, 1, 75, NULL, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `grades` VALUES (10, 5, 2, 70, NULL, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `grades` VALUES (11, 5, 3, 68, NULL, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `grades` VALUES (12, 5, 4, 72, NULL, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `grades` VALUES (13, 6, 1, 60, NULL, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `grades` VALUES (14, 6, 2, 65, NULL, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `grades` VALUES (15, 6, 3, 55, NULL, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `grades` VALUES (16, 6, 4, 58, NULL, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `grades` VALUES (17, 7, 1, 88, NULL, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `grades` VALUES (18, 7, 2, 85, NULL, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `grades` VALUES (19, 7, 3, 82, NULL, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `grades` VALUES (20, 7, 4, 86, NULL, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `grades` VALUES (21, 3, 5, 100, NULL, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `grades` VALUES (22, 3, 6, 88, NULL, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `grades` VALUES (23, 3, 7, 85, NULL, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `grades` VALUES (24, 3, 8, 80, NULL, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `grades` VALUES (25, 4, 5, 95, NULL, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `grades` VALUES (26, 4, 6, 90, NULL, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `grades` VALUES (27, 4, 7, 92, NULL, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `grades` VALUES (28, 4, 8, 88, NULL, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `grades` VALUES (29, 5, 5, 80, NULL, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `grades` VALUES (30, 5, 6, 72, NULL, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `grades` VALUES (31, 5, 7, 70, NULL, '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `grades` VALUES (32, 5, 8, 65, NULL, '2026-01-11 20:04:12', '2026-01-11 20:04:12');

-- ----------------------------
-- Table structure for messages
-- ----------------------------
DROP TABLE IF EXISTS `messages`;
CREATE TABLE `messages`  (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `title` varchar(200) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '消息标题',
  `content` text CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL COMMENT '消息内容',
  `type` enum('warning','notice','system') CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT 'notice' COMMENT '消息类型',
  `is_read` tinyint(1) NULL DEFAULT 0 COMMENT '是否已读',
  `related_id` int NULL DEFAULT NULL COMMENT '关联ID',
  `created_at` datetime NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `idx_user`(`user_id` ASC) USING BTREE,
  INDEX `idx_read`(`is_read` ASC) USING BTREE,
  CONSTRAINT `messages_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 8 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci COMMENT = '消息通知表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of messages
-- ----------------------------
INSERT INTO `messages` VALUES (1, 6, '学业预警: 单次成绩不及格预警', '您有一项考核成绩低于60分，请注意学习状态', 'warning', 1, NULL, '2026-01-11 20:24:57');
INSERT INTO `messages` VALUES (2, 6, '学业预警: 总评预测不及格', '根据当前成绩预测，您的总评成绩可能不及格', 'warning', 1, NULL, '2026-01-11 20:24:57');
INSERT INTO `messages` VALUES (3, 6, '学业预警: 单次成绩不及格预警', '您有一项考核成绩低于60分，请注意学习状态', 'warning', 1, NULL, '2026-01-11 20:59:51');
INSERT INTO `messages` VALUES (4, 6, '学业预警: 总评预测不及格', '根据当前成绩预测，您的总评成绩可能不及格', 'warning', 1, NULL, '2026-01-11 20:59:51');
INSERT INTO `messages` VALUES (5, 6, '学业预警: 单次成绩不及格预警', '您有一项考核成绩低于60分，请注意学习状态', 'warning', 1, NULL, '2026-01-11 21:10:20');
INSERT INTO `messages` VALUES (6, 10, '学业预警: 总评预测不及格', '根据当前成绩预测，您的总评成绩可能不及格', 'warning', 0, NULL, '2026-01-11 21:10:20');
INSERT INTO `messages` VALUES (7, 11, '学业预警: 总评预测不及格', '根据当前成绩预测，您的总评成绩可能不及格', 'warning', 0, NULL, '2026-01-11 21:10:20');

-- ----------------------------
-- Table structure for users
-- ----------------------------
DROP TABLE IF EXISTS `users`;
CREATE TABLE `users`  (
  `id` int NOT NULL AUTO_INCREMENT,
  `username` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '用户名/学号/工号',
  `password_hash` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '密码哈希',
  `name` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '姓名',
  `email` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '邮箱',
  `phone` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '手机号',
  `grade` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '年级，如2022级',
  `class_name` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '班级',
  `role` enum('teacher','student','admin') CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT 'student' COMMENT '角色',
  `avatar` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL COMMENT '头像URL',
  `is_active` tinyint(1) NULL DEFAULT 1 COMMENT '是否激活',
  `created_at` datetime NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `username`(`username` ASC) USING BTREE,
  INDEX `idx_username`(`username` ASC) USING BTREE,
  INDEX `idx_role`(`role` ASC) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 12 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci COMMENT = '用户表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of users
-- ----------------------------
INSERT INTO `users` VALUES (1, 'teacher001', '$2b$12$GyXI4ZrymRB7frsyoM0B9um3cM84vGLK.KkFKcBGewdXDGYfeCIRi', '张老师', 'teacher001@example.com', '13333333333', NULL, NULL, 'teacher', NULL, 1, '2026-01-11 20:04:12', '2026-01-11 21:28:48');
INSERT INTO `users` VALUES (2, 'teacher002', '$2b$12$GyXI4ZrymRB7frsyoM0B9um3cM84vGLK.KkFKcBGewdXDGYfeCIRi', '李老师', 'teacher002@example.com', NULL, NULL, NULL, 'teacher', NULL, 1, '2026-01-11 20:04:12', '2026-01-11 20:16:07');
INSERT INTO `users` VALUES (3, '2025001001', '$2b$12$GyXI4ZrymRB7frsyoM0B9um3cM84vGLK.KkFKcBGewdXDGYfeCIRi', '王小明', 'wang@example.com', NULL, '2025级', '计算机1班', 'student', NULL, 1, '2026-01-11 20:04:12', '2026-01-16 10:01:59');
INSERT INTO `users` VALUES (4, '2025001002', '$2b$12$GyXI4ZrymRB7frsyoM0B9um3cM84vGLK.KkFKcBGewdXDGYfeCIRi', '李小红', 'li@example.com', NULL, '2025级', '计算机1班', 'student', NULL, 1, '2026-01-11 20:04:12', '2026-01-16 10:01:59');
INSERT INTO `users` VALUES (5, '2025001003', '$2b$12$GyXI4ZrymRB7frsyoM0B9um3cM84vGLK.KkFKcBGewdXDGYfeCIRi', '张小华', 'zhang@example.com', NULL, '2025级', '计算机1班', 'student', NULL, 1, '2026-01-11 20:04:12', '2026-01-16 10:01:59');
INSERT INTO `users` VALUES (6, '2025001004', '$2b$12$GyXI4ZrymRB7frsyoM0B9um3cM84vGLK.KkFKcBGewdXDGYfeCIRi', '刘小强', 'liu@example.com', NULL, '2025级', '计算机2班', 'student', NULL, 1, '2026-01-11 20:04:12', '2026-01-16 10:01:59');
INSERT INTO `users` VALUES (7, '2025001005', '$2b$12$GyXI4ZrymRB7frsyoM0B9um3cM84vGLK.KkFKcBGewdXDGYfeCIRi', '赵小丽', 'zhao@example.com', NULL, '2025级', '计算机2班', 'student', NULL, 1, '2026-01-11 20:04:12', '2026-01-16 10:01:59');
INSERT INTO `users` VALUES (8, '202500001', '$2b$12$GyXI4ZrymRB7frsyoM0B9um3cM84vGLK.KkFKcBGewdXDGYfeCIRi', '测试', '5213611@163.com', NULL, '2025级', NULL, 'student', NULL, 1, '2026-01-11 20:06:50', '2026-01-16 09:52:58');
INSERT INTO `users` VALUES (9, 'testuser2025', '$2b$12$4qLfc7U2l2NsWsBqc/Cf9esb6jO8MPHZBvgWKw43zFi3hbLk5PbFe', '测试用户', NULL, NULL, 'test级', NULL, 'student', NULL, 1, '2026-01-11 20:07:35', '2026-01-16 09:52:58');
INSERT INTO `users` VALUES (10, '2025010101', '$2b$12$L.sXubx9aEWKkfQsr6THpuhGHl0rnlVA0wHGucI55FHDralpBhn1m', '张三', 'zhangsan@example.com', '13800138001', '2025级', '软件工程1班', 'student', NULL, 1, '2026-01-11 21:07:51', '2026-01-16 10:01:59');
INSERT INTO `users` VALUES (11, '2025010102', '$2b$12$ohB0sCwAj812j2YmM1W6weo4LHkdO.XJ4na7fpX81vNjScMJFAFUm', '李四', 'lisi@example.com', '13800138002', '2025级', '软件工程1班', 'student', NULL, 1, '2026-01-11 21:07:51', '2026-01-16 10:01:59');

-- ----------------------------
-- Table structure for warning_records
-- ----------------------------
DROP TABLE IF EXISTS `warning_records`;
CREATE TABLE `warning_records`  (
  `id` int NOT NULL AUTO_INCREMENT,
  `student_id` int NOT NULL,
  `rule_id` int NOT NULL,
  `status` enum('pending','handled','ignored') CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT 'pending' COMMENT '处理状态',
  `details` json NULL COMMENT '详情JSON',
  `handled_at` datetime NULL DEFAULT NULL COMMENT '处理时间',
  `handler_note` text CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL COMMENT '处理备注',
  `created_at` datetime NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `rule_id`(`rule_id` ASC) USING BTREE,
  INDEX `idx_student`(`student_id` ASC) USING BTREE,
  INDEX `idx_status`(`status` ASC) USING BTREE,
  CONSTRAINT `warning_records_ibfk_1` FOREIGN KEY (`student_id`) REFERENCES `users` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT,
  CONSTRAINT `warning_records_ibfk_2` FOREIGN KEY (`rule_id`) REFERENCES `warning_rules` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 8 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci COMMENT = '预警记录表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of warning_records
-- ----------------------------
INSERT INTO `warning_records` VALUES (1, 6, 1, 'handled', '{\"item\": \"期中考试\", \"score\": 55.0, \"threshold\": 60.0}', '2026-01-11 20:27:36', '已确认处理', '2026-01-11 20:24:57');
INSERT INTO `warning_records` VALUES (2, 6, 2, 'handled', '{\"threshold\": 60.0, \"total_score\": 59.2}', '2026-01-11 20:59:47', '已确认处理', '2026-01-11 20:24:57');
INSERT INTO `warning_records` VALUES (3, 6, 1, 'handled', '{\"item\": \"期中考试\", \"score\": 55.0, \"threshold\": 60.0}', '2026-01-11 21:08:29', '已确认处理', '2026-01-11 20:59:51');
INSERT INTO `warning_records` VALUES (4, 6, 2, 'pending', '{\"threshold\": 60.0, \"total_score\": 59.2}', NULL, NULL, '2026-01-11 20:59:51');
INSERT INTO `warning_records` VALUES (5, 6, 1, 'pending', '{\"item\": \"期中考试\", \"score\": 55.0, \"threshold\": 60.0}', NULL, NULL, '2026-01-11 21:10:20');
INSERT INTO `warning_records` VALUES (6, 10, 2, 'pending', '{\"threshold\": 60.0, \"total_score\": 0}', NULL, NULL, '2026-01-11 21:10:20');
INSERT INTO `warning_records` VALUES (7, 11, 2, 'pending', '{\"threshold\": 60.0, \"total_score\": 0}', NULL, NULL, '2026-01-11 21:10:20');

-- ----------------------------
-- Table structure for warning_rules
-- ----------------------------
DROP TABLE IF EXISTS `warning_rules`;
CREATE TABLE `warning_rules`  (
  `id` int NOT NULL AUTO_INCREMENT,
  `course_id` int NOT NULL,
  `name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '规则名称',
  `rule_type` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL COMMENT '规则类型',
  `condition` json NOT NULL COMMENT '规则条件JSON',
  `threshold` float NULL DEFAULT NULL COMMENT '阈值',
  `message` text CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL COMMENT '预警消息模板',
  `is_active` enum('active','inactive') CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT 'active' COMMENT '是否启用',
  `created_at` datetime NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `idx_course`(`course_id` ASC) USING BTREE,
  CONSTRAINT `warning_rules_ibfk_1` FOREIGN KEY (`course_id`) REFERENCES `courses` (`id`) ON DELETE CASCADE ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 3 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci COMMENT = '预警规则表' ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of warning_rules
-- ----------------------------
INSERT INTO `warning_rules` VALUES (1, 1, '单次成绩不及格预警', 'score_below', '{}', 60, '您有一项考核成绩低于60分，请注意学习状态', 'active', '2026-01-11 20:04:12', '2026-01-11 20:04:12');
INSERT INTO `warning_rules` VALUES (2, 1, '总评预测不及格', 'total_below', '{}', 60, '根据当前成绩预测，您的总评成绩可能不及格', 'active', '2026-01-11 20:04:12', '2026-01-11 20:04:12');

SET FOREIGN_KEY_CHECKS = 1;
