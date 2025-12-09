"""
社区模块数据库初始化脚本
"""
import sqlite3

# 连接数据库
conn = sqlite3.connect('learning_system.db')
cursor = conn.cursor()

# 创建帖子表
cursor.execute('''
CREATE TABLE IF NOT EXISTS posts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    title VARCHAR(200) NOT NULL,
    content TEXT NOT NULL,
    category VARCHAR(50) NOT NULL,
    tags VARCHAR(200),
    view_count INTEGER DEFAULT 0,
    like_count INTEGER DEFAULT 0,
    comment_count INTEGER DEFAULT 0,
    is_pinned BOOLEAN DEFAULT 0,
    is_essence BOOLEAN DEFAULT 0,
    is_deleted BOOLEAN DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
)
''')

# 创建评论表
cursor.execute('''
CREATE TABLE IF NOT EXISTS comments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    post_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    parent_id INTEGER,
    content TEXT NOT NULL,
    like_count INTEGER DEFAULT 0,
    is_deleted BOOLEAN DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (post_id) REFERENCES posts(id),
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (parent_id) REFERENCES comments(id)
)
''')

# 创建帖子点赞表
cursor.execute('''
CREATE TABLE IF NOT EXISTS post_likes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    post_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (post_id) REFERENCES posts(id),
    FOREIGN KEY (user_id) REFERENCES users(id),
    UNIQUE(post_id, user_id)
)
''')

# 创建帖子收藏表
cursor.execute('''
CREATE TABLE IF NOT EXISTS post_favorites (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    post_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (post_id) REFERENCES posts(id),
    FOREIGN KEY (user_id) REFERENCES users(id),
    UNIQUE(post_id, user_id)
)
''')

# 创建关注表
cursor.execute('''
CREATE TABLE IF NOT EXISTS follows (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    follower_id INTEGER NOT NULL,
    following_id INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (follower_id) REFERENCES users(id),
    FOREIGN KEY (following_id) REFERENCES users(id),
    UNIQUE(follower_id, following_id)
)
''')

# 创建用户积分记录表
cursor.execute('''
CREATE TABLE IF NOT EXISTS user_points (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    points INTEGER NOT NULL,
    action_type VARCHAR(50) NOT NULL,
    related_id INTEGER,
    description VARCHAR(200),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
)
''')

# 创建索引
cursor.execute('CREATE INDEX IF NOT EXISTS idx_posts_user_id ON posts(user_id)')
cursor.execute('CREATE INDEX IF NOT EXISTS idx_posts_category ON posts(category)')
cursor.execute('CREATE INDEX IF NOT EXISTS idx_posts_created_at ON posts(created_at)')
cursor.execute('CREATE INDEX IF NOT EXISTS idx_comments_post_id ON comments(post_id)')
cursor.execute('CREATE INDEX IF NOT EXISTS idx_comments_user_id ON comments(user_id)')
cursor.execute('CREATE INDEX IF NOT EXISTS idx_post_likes_post_id ON post_likes(post_id)')
cursor.execute('CREATE INDEX IF NOT EXISTS idx_post_likes_user_id ON post_likes(user_id)')
cursor.execute('CREATE INDEX IF NOT EXISTS idx_follows_follower_id ON follows(follower_id)')
cursor.execute('CREATE INDEX IF NOT EXISTS idx_follows_following_id ON follows(following_id)')

# 插入示例数据
sample_posts = [
    (1, '分享我的四级备考经验', '最近刚通过四级，想分享一些备考经验。首先是词汇积累...',  'learning', '四级,经验分享,单词'),
    (1, '今天学习效率好高！', '用了番茄工作法，一上午完成了3套真题！', 'learning', '学习方法,效率'),
    (1, '校园的银杏树好美', '秋天到了，学校的银杏叶黄了，分享几张照片~', 'campus', '校园,风景'),
    (1, '求助：高数这道题怎么做？', '线性代数的行列式计算，有人能帮忙看看吗？', 'qa', '数学,求助'),
    (1, '推荐一个好用的背单词APP', '最近在用一个背单词神器，记忆效果很好！', 'resource', '单词,APP,资源'),
]

for post in sample_posts:
    cursor.execute('''
        INSERT OR IGNORE INTO posts (user_id, title, content, category, tags, view_count, like_count)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (*post, 0, 0))

conn.commit()
conn.close()

print("✅ 社区模块数据库表创建成功！")
