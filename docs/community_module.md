# 学习社区模块实现文档

## 📋 概述

学习社区模块是一个完整的社区交流系统，支持用户发帖、评论、点赞、收藏、关注等社交功能，并集成了积分系统来激励用户参与。

## ✨ 核心功能

### 1. 帖子管理
- ✅ 发布帖子（支持标题、内容、分类、标签）
- ✅ 编辑帖子（仅作者可编辑）
- ✅ 删除帖子（软删除，仅作者可删除）
- ✅ 浏览帖子列表（支持分页、筛选、排序）
- ✅ 查看帖子详情（自动增加浏览量）

### 2. 分类系统
- 📚 **学习交流** - 学习方法、备考经验分享
- 🏫 **校园生活** - 校园活动、校园风景
- 📖 **资源分享** - 学习资料、工具推荐
- ❓ **问答求助** - 学习问题求助
- 💭 **随便聊聊** - 日常闲聊

### 3. 排序算法
- **最新排序** - 按发布时间降序
- **最热排序** - 热度 = 浏览数×0.1 + 点赞数×2 + 评论数×3
- **精华排序** - 仅显示精华帖子

### 4. 互动功能
- ❤️ 点赞/取消点赞（实时更新点赞数）
- ⭐ 收藏/取消收藏
- 💬 评论（支持多级评论/回复）
- 👤 关注/取消关注用户

### 5. 积分系统
| 行为 | 积分奖励 |
|-----|---------|
| 发布帖子 | +10分 |
| 发表评论 | +5分 |
| 被其他用户点赞 | +2分 |

### 6. 管理功能（管理员）
- 📌 置顶/取消置顶帖子
- ⭐ 设为精华/取消精华
- 🗑️ 删除/恢复帖子
- 📊 查看社区统计数据
- 🔍 按分类、状态筛选帖子

### 7. 热门话题
- 自动统计标签使用频率
- 显示前8个热门话题
- 点击话题标签可快速搜索

## 🗄️ 数据库设计

### 表结构

#### posts（帖子表）
```sql
id              INTEGER PRIMARY KEY
user_id         INTEGER         # 作者ID
title           VARCHAR(200)    # 标题
content         TEXT            # 内容
category        VARCHAR(50)     # 分类
tags            VARCHAR(200)    # 标签（逗号分隔）
view_count      INTEGER         # 浏览数
like_count      INTEGER         # 点赞数
comment_count   INTEGER         # 评论数
is_pinned       BOOLEAN         # 是否置顶
is_essence      BOOLEAN         # 是否精华
is_deleted      BOOLEAN         # 是否删除
created_at      TIMESTAMP
updated_at      TIMESTAMP
```

#### comments（评论表）
```sql
id              INTEGER PRIMARY KEY
post_id         INTEGER         # 帖子ID
user_id         INTEGER         # 评论者ID
parent_id       INTEGER         # 父评论ID（用于回复）
content         TEXT            # 评论内容
like_count      INTEGER         # 点赞数
is_deleted      BOOLEAN
created_at      TIMESTAMP
```

#### post_likes（点赞表）
```sql
id              INTEGER PRIMARY KEY
post_id         INTEGER
user_id         INTEGER
created_at      TIMESTAMP
UNIQUE(post_id, user_id)
```

#### post_favorites（收藏表）
```sql
id              INTEGER PRIMARY KEY
post_id         INTEGER
user_id         INTEGER
created_at      TIMESTAMP
UNIQUE(post_id, user_id)
```

#### follows（关注表）
```sql
id              INTEGER PRIMARY KEY
follower_id     INTEGER         # 关注者ID
following_id    INTEGER         # 被关注者ID
created_at      TIMESTAMP
UNIQUE(follower_id, following_id)
```

#### user_points（积分记录表）
```sql
id              INTEGER PRIMARY KEY
user_id         INTEGER
points          INTEGER         # 积分变化（正数增加，负数减少）
action_type     VARCHAR(50)     # 行为类型（post/comment/like）
related_id      INTEGER         # 关联对象ID
description     VARCHAR(200)    # 描述
created_at      TIMESTAMP
```

## 🔌 API接口

### 帖子相关

#### 获取帖子列表
```
GET /api/community/posts
参数:
  - page: 页码（默认1）
  - page_size: 每页数量（默认10）
  - category: 分类筛选
  - keyword: 关键词搜索
  - sort_by: 排序方式（latest/hot/essence）
```

#### 获取帖子详情
```
GET /api/community/posts/{id}
```

#### 创建帖子
```
POST /api/community/posts
请求体:
{
  "title": "帖子标题",
  "content": "帖子内容",
  "category": "learning",
  "tags": "标签1,标签2"
}
```

#### 更新帖子
```
PUT /api/community/posts/{id}
请求体: 同创建帖子
```

#### 删除帖子
```
DELETE /api/community/posts/{id}
```

#### 点赞/取消点赞
```
POST /api/community/posts/{id}/like
返回: { "is_liked": true/false, "like_count": 10 }
```

#### 收藏/取消收藏
```
POST /api/community/posts/{id}/favorite
返回: { "is_favorited": true/false }
```

### 评论相关

#### 获取评论列表
```
GET /api/community/posts/{post_id}/comments
```

#### 创建评论
```
POST /api/community/posts/{post_id}/comments
请求体:
{
  "content": "评论内容",
  "parent_id": null  # 可选，回复某条评论时传递
}
```

### 用户相关

#### 获取用户社区资料
```
GET /api/community/users/{user_id}/profile
返回:
{
  "user_id": 1,
  "username": "张三",
  "avatar": "/static/avatars/xxx.jpg",
  "total_posts": 10,
  "total_comments": 25,
  "total_likes": 50,
  "total_followers": 15,
  "total_following": 20,
  "total_points": 230,
  "is_following": false
}
```

#### 关注/取消关注
```
POST /api/community/users/{user_id}/follow
返回: { "is_following": true/false }
```

### 统计相关

#### 获取分类统计
```
GET /api/community/stats/categories
返回: [
  { "category": "learning", "count": 45 },
  { "category": "campus", "count": 30 }
]
```

#### 获取热门话题
```
GET /api/community/stats/hot-topics
返回: [
  { "tag": "四级", "count": 25 },
  { "tag": "学习方法", "count": 18 }
]
```

## 📁 文件结构

```
backend/
├── app/
│   ├── models/
│   │   └── community.py         # 社区数据模型
│   ├── schemas/
│   │   └── community.py         # Pydantic模式
│   ├── api/
│   │   └── community.py         # API路由
│   └── ...
├── scripts/
│   └── init_community_data.py   # 数据库初始化脚本
└── ...

frontend/
├── src/
│   ├── api/
│   │   └── community.js         # API客户端
│   ├── views/
│   │   ├── Community.vue        # 社区列表页
│   │   ├── CommunityDetail.vue  # 帖子详情页
│   │   └── admin/
│   │       └── Community.vue    # 管理员社区管理
│   └── ...
└── ...
```

## 🚀 使用指南

### 用户端

1. **浏览帖子**
   - 访问 `/community` 查看帖子列表
   - 使用分类标签筛选内容
   - 使用搜索框搜索关键词
   - 选择排序方式（最新/最热/精华）

2. **发布帖子**
   - 点击"发布帖子"按钮
   - 填写标题、选择分类、输入内容
   - 可选添加标签（逗号分隔）
   - 点击"发布"（获得10积分）

3. **参与互动**
   - 点击帖子进入详情页
   - 点赞、收藏、评论
   - 关注感兴趣的用户

4. **查看个人资料**
   - 点击用户头像查看社区资料
   - 查看发帖数、评论数、积分等统计

### 管理员

1. **访问管理后台**
   - 登录管理员账号
   - 进入 `/admin/community`

2. **管理帖子**
   - 查看所有帖子
   - 置顶重要帖子
   - 标记精华内容
   - 删除违规帖子

3. **查看统计**
   - 总帖子数
   - 总评论数
   - 活跃用户数
   - 今日新帖数

## 🎯 特色功能

### 1. 智能热度算法
帖子热度综合考虑：
- 浏览量（权重0.1）
- 点赞数（权重2）
- 评论数（权重3）

这样可以避免单纯刷浏览量，真正反映帖子的互动热度。

### 2. 软删除机制
- 删除的帖子不会真正从数据库移除
- 管理员可以恢复误删的帖子
- 保留完整的数据记录

### 3. 多级评论
- 支持对帖子评论
- 支持对评论回复
- 通过 `parent_id` 实现评论树结构

### 4. 实时统计
- 浏览数自动增加
- 点赞数实时更新
- 评论数自动计数

### 5. 权限控制
- 只有作者可以编辑/删除自己的帖子
- 管理员可以管理所有帖子
- 登录用户才能发帖、评论、点赞

## 📊 示例数据

系统初始化时会自动创建5条示例帖子：

1. "分享我的四级备考经验" - 学习交流类
2. "今天学习效率好高！" - 学习交流类
3. "校园的银杏树好美" - 校园生活类
4. "求助：高数这道题怎么做？" - 问答求助类
5. "推荐一个好用的背单词APP" - 资源分享类

## 🔧 技术栈

### 后端
- FastAPI - Web框架
- SQLAlchemy - ORM
- Pydantic - 数据验证
- SQLite - 数据库

### 前端
- Vue 3 - 框架
- Element Plus - UI组件库
- Vue Router - 路由
- Axios - HTTP客户端

## 📝 待优化功能

1. **富文本编辑器**
   - 支持Markdown格式
   - 支持图片上传
   - 支持代码高亮

2. **图片上传**
   - 帖子配图
   - 评论插图

3. **通知系统**
   - 被点赞通知
   - 被评论通知
   - 被关注通知

4. **私信功能**
   - 用户间私信
   - 消息列表

5. **举报机制**
   - 举报违规内容
   - 管理员审核

6. **搜索优化**
   - 全文搜索
   - 按用户搜索
   - 搜索历史

## 🎉 总结

学习社区模块为学习系统增加了社交属性，用户可以在学习之余：
- 📝 分享学习心得和备考经验
- 🤝 结识志同道合的学习伙伴
- 💡 获取学习资源和方法建议
- ❓ 求助学习中遇到的问题
- 🌟 通过积分系统获得成就感

这不仅能提高用户的学习积极性，还能营造良好的学习氛围，形成互帮互助的学习社区！
