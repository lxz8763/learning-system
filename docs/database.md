# 📊 数据库设计文档

## 概述

本系统采用关系型数据库（支持 SQLite / MySQL），包含以下核心数据表。

## ER 图

```
┌─────────────┐       ┌─────────────────────┐       ┌─────────────┐
│   users     │       │  user_word_records  │       │    words    │
├─────────────┤       ├─────────────────────┤       ├─────────────┤
│ id (PK)     │◄──────│ user_id (FK)        │       │ id (PK)     │
│ username    │       │ word_id (FK)        │──────►│ word        │
│ email       │       │ repetitions         │       │ meaning     │
│ password    │       │ ease_factor         │       │ category    │
│ streak_days │       │ interval            │       │ difficulty  │
└─────────────┘       │ next_review_date    │       └─────────────┘
       │              │ wrong_count         │
       │              └─────────────────────┘
       │
       │              ┌─────────────────────┐
       │              │    daily_tasks      │
       ├──────────────┤─────────────────────┤
       │              │ id (PK)             │
       │              │ user_id (FK)        │
       │              │ date                │
       │              │ planned_words       │
       │              │ completed_words     │
       │              │ is_checked_in       │
       │              └─────────────────────┘
       │
       │              ┌─────────────────────┐
       │              │    todo_items       │
       ├──────────────┤─────────────────────┤
       │              │ id (PK)             │
       │              │ user_id (FK)        │
       │              │ content             │
       │              │ is_completed        │
       │              │ date                │
       │              └─────────────────────┘
       │
       │              ┌─────────────────────┐
       │              │      notes          │
       └──────────────┤─────────────────────┤
                      │ id (PK)             │
                      │ user_id (FK)        │
                      │ course_name         │
                      │ chapter             │
                      │ content             │
                      │ ai_summary          │
                      └─────────────────────┘
```

## 数据表详细设计

### 1. users - 用户表

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INT | PK, AUTO_INCREMENT | 用户ID |
| username | VARCHAR(50) | UNIQUE, NOT NULL | 用户名 |
| email | VARCHAR(100) | UNIQUE, NOT NULL | 邮箱 |
| password_hash | VARCHAR(255) | NOT NULL | 密码哈希 |
| nickname | VARCHAR(50) | NULL | 昵称 |
| avatar | VARCHAR(255) | NULL | 头像URL |
| streak_days | INT | DEFAULT 0 | 连续打卡天数 |
| total_study_time | INT | DEFAULT 0 | 总学习时间(分钟) |
| is_active | BOOLEAN | DEFAULT TRUE | 是否激活 |
| is_admin | BOOLEAN | DEFAULT FALSE | 是否管理员 |
| created_at | DATETIME | DEFAULT NOW | 创建时间 |
| updated_at | DATETIME | ON UPDATE NOW | 更新时间 |
| last_login | DATETIME | NULL | 最后登录时间 |

### 2. words - 单词表

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INT | PK, AUTO_INCREMENT | 单词ID |
| word | VARCHAR(100) | UNIQUE, NOT NULL | 单词 |
| meaning | TEXT | NOT NULL | 中文释义 |
| pronunciation | VARCHAR(100) | NULL | 音标 |
| example | TEXT | NULL | 例句 |
| category | VARCHAR(50) | INDEX | 分类(CET4/CET6等) |
| difficulty | INT | DEFAULT 1 | 难度(1-5) |
| created_at | DATETIME | DEFAULT NOW | 创建时间 |

### 3. user_word_records - 用户单词学习记录表

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INT | PK, AUTO_INCREMENT | 记录ID |
| user_id | INT | FK -> users.id | 用户ID |
| word_id | INT | FK -> words.id | 单词ID |
| repetitions | INT | DEFAULT 0 | 重复次数(SM2) |
| ease_factor | FLOAT | DEFAULT 2.5 | 难度因子(SM2) |
| interval | INT | DEFAULT 0 | 复习间隔天数 |
| next_review_date | DATE | DEFAULT TODAY | 下次复习日期 |
| review_count | INT | DEFAULT 0 | 总复习次数 |
| wrong_count | INT | DEFAULT 0 | 错误次数 |
| first_learned_at | DATETIME | DEFAULT NOW | 首次学习时间 |
| last_reviewed_at | DATETIME | NULL | 最后复习时间 |

**索引**: (user_id, word_id) UNIQUE

### 4. daily_tasks - 每日学习任务表

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INT | PK, AUTO_INCREMENT | 任务ID |
| user_id | INT | FK -> users.id | 用户ID |
| date | DATE | NOT NULL, INDEX | 日期 |
| planned_words | INT | DEFAULT 20 | 计划学习单词数 |
| planned_review | INT | DEFAULT 10 | 计划复习单词数 |
| completed_words | INT | DEFAULT 0 | 已完成学习 |
| completed_review | INT | DEFAULT 0 | 已完成复习 |
| study_duration | INT | DEFAULT 0 | 学习时长(分钟) |
| is_checked_in | BOOLEAN | DEFAULT FALSE | 是否打卡 |
| created_at | DATETIME | DEFAULT NOW | 创建时间 |

**索引**: (user_id, date) UNIQUE

### 5. todo_items - 待办事项表

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INT | PK, AUTO_INCREMENT | 待办ID |
| user_id | INT | FK -> users.id | 用户ID |
| date | DATE | NOT NULL, INDEX | 日期 |
| content | VARCHAR(500) | NOT NULL | 内容 |
| is_completed | BOOLEAN | DEFAULT FALSE | 是否完成 |
| priority | INT | DEFAULT 0 | 优先级(0普通/1重要/2紧急) |
| created_at | DATETIME | DEFAULT NOW | 创建时间 |
| completed_at | DATETIME | NULL | 完成时间 |

### 6. notes - 学习笔记表

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INT | PK, AUTO_INCREMENT | 笔记ID |
| user_id | INT | FK -> users.id | 用户ID |
| course_name | VARCHAR(100) | NOT NULL, INDEX | 课程名称 |
| chapter | VARCHAR(100) | NULL | 章节 |
| title | VARCHAR(200) | NOT NULL | 标题 |
| content | TEXT | NOT NULL | 内容 |
| keywords | VARCHAR(500) | NULL | 关键词(逗号分隔) |
| ai_summary | TEXT | NULL | AI生成的总结 |
| created_at | DATETIME | DEFAULT NOW | 创建时间 |
| updated_at | DATETIME | ON UPDATE NOW | 更新时间 |

### 7. review_plans - 复习计划表

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INT | PK, AUTO_INCREMENT | 计划ID |
| user_id | INT | FK -> users.id | 用户ID |
| course_name | VARCHAR(100) | NOT NULL | 课程名称 |
| exam_date | DATETIME | NOT NULL | 考试日期 |
| plan_content | TEXT | NULL | AI生成的复习计划 |
| created_at | DATETIME | DEFAULT NOW | 创建时间 |
| updated_at | DATETIME | ON UPDATE NOW | 更新时间 |

## SM2 算法字段说明

在 `user_word_records` 表中，以下字段用于 SM2 间隔重复算法：

- **repetitions**: 连续正确回答的次数。回答错误时重置为 0
- **ease_factor**: 难度因子，初始值 2.5，范围 [1.3, ∞)，值越大表示单词越容易
- **interval**: 下次复习的间隔天数
- **next_review_date**: 根据 interval 计算的下次复习日期

## 索引策略

1. **用户查询优化**
   - `users.username` - 唯一索引，用于登录
   - `users.email` - 唯一索引，用于注册验证

2. **学习记录查询优化**
   - `user_word_records(user_id, next_review_date)` - 复合索引，用于获取今日复习单词
   - `user_word_records(user_id, wrong_count)` - 复合索引，用于错词本查询

3. **任务查询优化**
   - `daily_tasks(user_id, date)` - 唯一复合索引
   - `todo_items(user_id, date)` - 复合索引

4. **笔记查询优化**
   - `notes(user_id, course_name)` - 复合索引，用于按课程筛选
