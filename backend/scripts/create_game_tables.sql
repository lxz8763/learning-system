-- 游戏表
CREATE TABLE IF NOT EXISTS games (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    slug VARCHAR(50) UNIQUE NOT NULL,
    category VARCHAR(20) NOT NULL,
    description TEXT,
    icon VARCHAR(10) DEFAULT '🎮',
    difficulty INTEGER DEFAULT 1,
    sort_order INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 游戏记录表
CREATE TABLE IF NOT EXISTS game_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    game_id INTEGER NOT NULL,
    score INTEGER NOT NULL,
    level_reached INTEGER DEFAULT 1,
    time_spent INTEGER,
    game_data TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (game_id) REFERENCES games(id)
);

-- 游戏成就表
CREATE TABLE IF NOT EXISTS game_achievements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    slug VARCHAR(50) UNIQUE NOT NULL,
    description TEXT,
    icon VARCHAR(10) DEFAULT '🏆',
    condition_type VARCHAR(20) NOT NULL,
    condition_value INTEGER NOT NULL,
    game_id INTEGER,
    sort_order INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (game_id) REFERENCES games(id)
);

-- 用户成就表
CREATE TABLE IF NOT EXISTS user_achievements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    achievement_id INTEGER NOT NULL,
    unlocked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (achievement_id) REFERENCES game_achievements(id),
    UNIQUE(user_id, achievement_id)
);

-- 游戏统计表
CREATE TABLE IF NOT EXISTS game_stats (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    game_id INTEGER NOT NULL,
    total_plays INTEGER DEFAULT 0,
    best_score INTEGER DEFAULT 0,
    total_time INTEGER DEFAULT 0,
    avg_score FLOAT DEFAULT 0,
    last_played_at TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (game_id) REFERENCES games(id),
    UNIQUE(user_id, game_id)
);

CREATE INDEX IF NOT EXISTS idx_game_records_user ON game_records(user_id);
CREATE INDEX IF NOT EXISTS idx_game_records_game ON game_records(game_id);
CREATE INDEX IF NOT EXISTS idx_game_records_created ON game_records(created_at);
CREATE INDEX IF NOT EXISTS idx_user_achievements_user ON user_achievements(user_id);
CREATE INDEX IF NOT EXISTS idx_game_stats_user ON game_stats(user_id);

INSERT OR IGNORE INTO games (name, slug, category, description, icon, difficulty, sort_order) VALUES
('卡片记忆', 'memory-cards', 'memory', '翻转卡片找到相同的图案，训练你的短期记忆能力', '🃏', 2, 1),
('数字序列', 'number-sequence', 'memory', '记住并重复数字序列，挑战你的记忆容量', '🔢', 3, 2),
('舒尔特方格', 'schulte-grid', 'attention', '按顺序点击数字，提升注意力和反应速度', '🎯', 2, 3),
('找不同', 'spot-difference', 'attention', '在两张图片中找出所有不同之处', '��', 2, 4),
('2048', 'game-2048', 'logic', '合并数字方块达到2048，经典数字逻辑游戏', '🎲', 3, 5),
('推箱子', 'sokoban', 'logic', '推动箱子到指定位置，锻炼空间想象力', '📦', 4, 6),
('颜色填充', 'color-fill', 'relax', '点击填充相同颜色，享受放松的填色时光', '🎨', 1, 7),
('简易数独', 'sudoku', 'logic', '4x4或6x6数独，适合休闲时刻', '🧩', 3, 8);

INSERT OR IGNORE INTO game_achievements (name, slug, description, icon, condition_type, condition_value, game_id) VALUES
('初次尝试', 'first-try', '完成第一次游戏', '🎯', 'play_count', 1, NULL),
('游戏达人', 'game-master', '累计游戏50次', '🏆', 'play_count', 50, NULL),
('记忆大师', 'memory-master', '记忆类游戏得分超过1000', '🧠', 'score', 1000, 1),
('闪电反应', 'quick-response', '舒尔特方格10秒内完成', '⚡', 'score', 10, 3),
('2048达成', '2048-achieved', '成功合成2048方块', '🎉', 'score', 2048, 5),
('连续游戏', 'consecutive-days', '连续7天游戏', '📅', 'consecutive_days', 7, NULL);
