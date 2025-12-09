"""
学习任务相关数据模型
"""
from datetime import datetime, date
from sqlalchemy import Column, Integer, String, DateTime, Date, Boolean, ForeignKey, Text

from app.core.database import Base


class DailyTask(Base):
    """每日学习任务表"""
    __tablename__ = "daily_tasks"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    date = Column(Date, nullable=False, index=True)
    
    # 计划
    planned_words = Column(Integer, default=20)  # 计划学习单词数
    planned_review = Column(Integer, default=10)  # 计划复习单词数
    
    # 完成情况
    completed_words = Column(Integer, default=0)  # 已完成学习
    completed_review = Column(Integer, default=0)  # 已完成复习
    study_duration = Column(Integer, default=0)  # 学习时长（分钟）
    
    # 打卡状态
    is_checked_in = Column(Boolean, default=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        {'sqlite_autoincrement': True},
    )


class TodoItem(Base):
    """待办事项表（计划本）"""
    __tablename__ = "todo_items"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    date = Column(Date, nullable=False, index=True)
    
    content = Column(String(500), nullable=False)
    is_completed = Column(Boolean, default=False)
    priority = Column(Integer, default=0)  # 优先级 0-普通 1-重要 2-紧急
    
    # 任务类型: daily-今日, weekly-本周, monthly-本月, yearly-今年
    todo_type = Column(String(20), default='daily')
    # 截止日期
    due_date = Column(Date, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)


class Note(Base):
    """学习笔记表"""
    __tablename__ = "notes"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    title = Column(String(200), nullable=False)  # 笔记标题
    content = Column(Text, nullable=False)  # 笔记内容（Markdown格式）
    
    # 关联信息（不使用外键约束，因为words表在不同的模型文件中）
    word_id = Column(Integer, nullable=True)  # 可关联单词ID
    tags = Column(String(500), nullable=True)  # 标签，逗号分隔
    
    # 笔记分类
    category = Column(String(50), default='general')  # general, vocabulary, grammar, reading
    
    # AI辅助
    ai_summary = Column(Text, nullable=True)  # AI生成的摘要
    
    # 收藏状态
    is_starred = Column(Boolean, default=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class NoteCategory(Base):
    """笔记自定义类别表"""
    __tablename__ = "note_categories"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    name = Column(String(50), nullable=False)  # 类别名称
    icon = Column(String(50), default='📁')  # 类别图标（emoji）
    color = Column(String(20), default='#409eff')  # 类别颜色
    sort_order = Column(Integer, default=0)  # 排序顺序
    is_visible = Column(Boolean, default=True)  # 是否在统计卡片显示
    
    created_at = Column(DateTime, default=datetime.utcnow)


class NoteTag(Base):
    """笔记标签表"""
    __tablename__ = "note_tags"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    name = Column(String(50), nullable=False)  # 标签名称
    color = Column(String(20), default='#909399')  # 标签颜色
    
    created_at = Column(DateTime, default=datetime.utcnow)


class NoteTagRelation(Base):
    """笔记-标签关联表"""
    __tablename__ = "note_tag_relations"
    
    id = Column(Integer, primary_key=True, index=True)
    note_id = Column(Integer, ForeignKey("notes.id", ondelete="CASCADE"), nullable=False, index=True)
    tag_id = Column(Integer, ForeignKey("note_tags.id", ondelete="CASCADE"), nullable=False, index=True)


# ==================== 英语学习模块 ====================

class ListeningMaterial(Base):
    """听力材料表"""
    __tablename__ = "listening_materials"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)  # 材料标题
    description = Column(Text, nullable=True)  # 描述
    
    # 音频信息
    audio_url = Column(String(500), nullable=True)  # 音频URL
    audio_text = Column(Text, nullable=True)  # 音频原文
    audio_translation = Column(Text, nullable=True)  # 中文翻译
    duration = Column(Integer, default=0)  # 时长（秒）
    
    # 分类
    category = Column(String(50), default='daily')  # daily-日常对话, news-新闻, academic-学术, business-商务
    difficulty = Column(String(20), default='medium')  # easy, medium, hard
    
    # 练习类型: dictation-听写, choice-选择, ordering-排序
    exercise_type = Column(String(20), default='dictation')
    
    # 练习数据（JSON格式）
    exercises = Column(Text, nullable=True)  # 练习题目JSON
    
    # 统计
    play_count = Column(Integer, default=0)
    
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class ReadingArticle(Base):
    """阅读文章表"""
    __tablename__ = "reading_articles"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(300), nullable=False)  # 文章标题
    summary = Column(Text, nullable=True)  # 文章摘要
    
    # 文章内容
    content = Column(Text, nullable=False)  # 文章正文（可以是JSON格式的段落数组）
    translation = Column(Text, nullable=True)  # 中文翻译（JSON格式的段落数组）
    
    # 分类
    category = Column(String(50), default='technology')  # technology, society, culture, business, education, nature
    difficulty = Column(String(20), default='medium')  # easy, medium, hard
    
    # 练习类型: comprehension-阅读理解, cloze-完形填空, ordering-段落排序
    exercise_type = Column(String(20), default='comprehension')
    
    # 练习题目（JSON格式）
    questions = Column(Text, nullable=True)
    
    # 统计
    word_count = Column(Integer, default=0)  # 单词数
    read_time = Column(Integer, default=0)  # 预计阅读时间（分钟）
    view_count = Column(Integer, default=0)  # 阅读次数
    
    # 封面图
    cover_image = Column(String(500), nullable=True)
    
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class SpeakingScenario(Base):
    """口语情景表"""
    __tablename__ = "speaking_scenarios"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)  # 情景名称
    description = Column(Text, nullable=True)  # 情景描述
    emoji = Column(String(10), default='💬')  # 情景图标
    
    # 分类
    category = Column(String(50), default='daily')  # daily-日常, business-商务, academic-学术, travel-旅游
    difficulty = Column(String(20), default='medium')  # easy, medium, hard
    
    # 对话角色
    user_role = Column(String(50), default='用户')  # 用户扮演的角色
    ai_role = Column(String(50), default='AI')  # AI扮演的角色
    
    # 对话内容（JSON格式）
    dialogue_script = Column(Text, nullable=True)  # 对话脚本
    
    # 统计
    practice_count = Column(Integer, default=0)
    
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class SpeakingSentence(Base):
    """口语跟读句子表"""
    __tablename__ = "speaking_sentences"
    
    id = Column(Integer, primary_key=True, index=True)
    english = Column(Text, nullable=False)  # 英文句子
    chinese = Column(Text, nullable=True)  # 中文翻译
    
    # 音频
    audio_url = Column(String(500), nullable=True)  # 标准发音URL
    
    # 分类
    category = Column(String(50), default='daily')  # daily, business, academic, news
    difficulty = Column(String(20), default='medium')  # easy, medium, hard
    
    # 统计
    practice_count = Column(Integer, default=0)
    
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class UserPracticeRecord(Base):
    """用户练习记录表"""
    __tablename__ = "user_practice_records"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # 练习类型: listening, reading, speaking
    practice_type = Column(String(20), nullable=False)
    
    # 关联的材料ID
    material_id = Column(Integer, nullable=False)
    
    # 练习结果
    score = Column(Integer, default=0)  # 得分（0-100）
    correct_count = Column(Integer, default=0)  # 正确数
    total_count = Column(Integer, default=0)  # 总题数
    
    # 详细数据（JSON格式）
    detail = Column(Text, nullable=True)  # 答题详情
    
    # 耗时（秒）
    duration = Column(Integer, default=0)
    
    # 是否收藏
    is_bookmarked = Column(Boolean, default=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)


class UserWordNote(Base):
    """用户生词本（阅读中的生词）"""
    __tablename__ = "user_word_notes"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    word = Column(String(100), nullable=False)  # 单词
    phonetic = Column(String(100), nullable=True)  # 音标
    meaning = Column(Text, nullable=True)  # 释义
    
    # 来源
    source_type = Column(String(20), default='reading')  # reading, listening
    source_id = Column(Integer, nullable=True)  # 来源材料ID
    
    created_at = Column(DateTime, default=datetime.utcnow)

