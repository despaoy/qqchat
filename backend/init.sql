-- ============================================
-- QQ智能助手数据库初始化脚本
-- ============================================

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ============================================
-- 消息记录表
-- ============================================
CREATE TABLE IF NOT EXISTS `message_records` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键ID',
    `session_type` VARCHAR(20) NOT NULL COMMENT '会话类型: group/private',
    `session_id` VARCHAR(50) NOT NULL COMMENT '会话ID',
    `session_name` VARCHAR(100) DEFAULT NULL COMMENT '会话名称',
    `user_id` VARCHAR(50) NOT NULL COMMENT '用户QQ号',
    `user_name` VARCHAR(100) DEFAULT NULL COMMENT '用户昵称',
    `message` TEXT NOT NULL COMMENT '用户消息',
    `reply` TEXT NOT NULL COMMENT '机器人回复',
    `model_name` VARCHAR(100) DEFAULT NULL COMMENT '使用的模型名称',
    `lora_name` VARCHAR(100) DEFAULT NULL COMMENT '使用的LoRA名称',
    `cost_time` FLOAT DEFAULT NULL COMMENT '响应耗时(秒)',
    `tokens_used` INT DEFAULT NULL COMMENT '使用的token数',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    PRIMARY KEY (`id`),
    INDEX `idx_session` (`session_type`, `session_id`),
    INDEX `idx_user` (`user_id`),
    INDEX `idx_created` (`created_at`),
    INDEX `idx_model` (`model_name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='消息记录表';

-- ============================================
-- LoRA模型表
-- ============================================
CREATE TABLE IF NOT EXISTS `lora_models` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键ID',
    `name` VARCHAR(100) NOT NULL COMMENT '模型名称',
    `description` TEXT DEFAULT NULL COMMENT '模型描述',
    `status` VARCHAR(20) NOT NULL DEFAULT 'inactive' COMMENT '状态: active/inactive/training',
    `style` VARCHAR(50) DEFAULT NULL COMMENT '风格类型',
    `file_path` VARCHAR(500) DEFAULT NULL COMMENT '模型文件路径',
    `size` VARCHAR(50) DEFAULT NULL COMMENT '模型大小',
    `trained_steps` INT DEFAULT 0 COMMENT '已训练步数',
    `total_steps` INT DEFAULT 5000 COMMENT '总训练步数',
    `base_model` VARCHAR(100) DEFAULT NULL COMMENT '基座模型',
    `created_by` VARCHAR(100) DEFAULT NULL COMMENT '创建者',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_name` (`name`),
    INDEX `idx_status` (`status`),
    INDEX `idx_created` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='LoRA模型表';

-- ============================================
-- 系统配置表
-- ============================================
CREATE TABLE IF NOT EXISTS `system_config` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键ID',
    `config_key` VARCHAR(100) NOT NULL COMMENT '配置键',
    `config_value` TEXT DEFAULT NULL COMMENT '配置值',
    `config_type` VARCHAR(20) DEFAULT 'string' COMMENT '配置类型',
    `description` VARCHAR(255) DEFAULT NULL COMMENT '配置描述',
    `is_public` TINYINT(1) DEFAULT 0 COMMENT '是否公开',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_key` (`config_key`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='系统配置表';

-- ============================================
-- 知识库文档表
-- ============================================
CREATE TABLE IF NOT EXISTS `knowledge_docs` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键ID',
    `title` VARCHAR(200) NOT NULL COMMENT '文档标题',
    `content` LONGTEXT DEFAULT NULL COMMENT '文档内容',
    `category` VARCHAR(100) DEFAULT NULL COMMENT '分类',
    `source_url` VARCHAR(500) DEFAULT NULL COMMENT '来源URL',
    `file_path` VARCHAR(500) DEFAULT NULL COMMENT '文件路径',
    `embedding` JSON DEFAULT NULL COMMENT '向量嵌入',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    
    PRIMARY KEY (`id`),
    INDEX `idx_category` (`category`),
    INDEX `idx_created` (`created_at`),
    FULLTEXT KEY `ft_title_content` (`title`, `content`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='知识库文档表';

-- ============================================
-- 插入默认配置
-- ============================================
INSERT INTO `system_config` (`config_key`, `config_value`, `config_type`, `description`, `is_public`) VALUES
('bot_name', 'QQ智能助手', 'string', '机器人名称', 1),
('auto_reply', 'true', 'boolean', '是否自动回复', 1),
('group_reply', 'true', 'boolean', '是否在群聊回复', 1),
('private_reply', 'true', 'boolean', '是否在私聊回复', 1),
('reply_delay', '1', 'number', '回复延迟时间(秒)', 1),
('model_provider', 'mock', 'string', '模型提供商', 1),
('base_model', 'Qwen2.5-7B', 'string', '基座模型', 1),
('temperature', '0.7', 'number', '温度参数', 1),
('max_tokens', '2048', 'number', '最大生成长度', 1),
('use_knowledge_base', 'false', 'boolean', '是否使用知识库', 1)
ON DUPLICATE KEY UPDATE `updated_at` = CURRENT_TIMESTAMP;

-- ============================================
-- 插入示例LoRA模型
-- ============================================
INSERT INTO `lora_models` (`name`, `description`, `status`, `style`, `size`, `trained_steps`, `total_steps`, `base_model`) VALUES
('默认风格', '平衡的回复风格，适合大多数场景', 'active', 'friendly', '128MB', 5000, 5000, 'Qwen2.5-7B'),
('技术模式', '专业的技术解答风格，适合开发群', 'inactive', 'technical', '156MB', 8000, 8000, 'Qwen2.5-7B'),
('闲聊模式', '轻松幽默的聊天风格', 'inactive', 'casual', '96MB', 3000, 5000, 'Qwen2.5-7B')
ON DUPLICATE KEY UPDATE `updated_at` = CURRENT_TIMESTAMP;

SET FOREIGN_KEY_CHECKS = 1;

-- ============================================
-- 初始化完成
-- ============================================
