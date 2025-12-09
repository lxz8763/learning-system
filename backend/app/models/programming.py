"""
编程学习模块数据模型
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.core.database import Base


class ProgrammingLanguage(Base):
    """编程语言"""
    __tablename__ = "programming_languages"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False)  # Python, C, C++, Java
    slug = Column(String(50), unique=True, nullable=False)  # python, c, cpp, java
    icon = Column(String(50), default="💻")  # 图标
    color = Column(String(20), default="#409eff")  # 主题色
    description = Column(Text)  # 语言简介
    difficulty = Column(Integer, default=1)  # 难度 1-5
    sort_order = Column(Integer, default=0)  # 排序
    is_active = Column(Boolean, default=True)  # 是否启用
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # 关系
    courses = relationship("ProgrammingCourse", back_populates="language")


class ProgrammingCourse(Base):
    """编程课程"""
    __tablename__ = "programming_courses"
    
    id = Column(Integer, primary_key=True, index=True)
    language_id = Column(Integer, ForeignKey("programming_languages.id"), nullable=False)
    title = Column(String(200), nullable=False)  # 课程标题
    description = Column(Text)  # 课程描述
    level = Column(String(20), default="beginner")  # beginner, basic, advanced, project
    level_name = Column(String(50), default="入门")  # 入门, 基础, 进阶, 实战
    icon = Column(String(50), default="📖")
    sort_order = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # 关系
    language = relationship("ProgrammingLanguage", back_populates="courses")
    lessons = relationship("ProgrammingLesson", back_populates="course", order_by="ProgrammingLesson.sort_order")


class ProgrammingLesson(Base):
    """课程章节/知识点"""
    __tablename__ = "programming_lessons"
    
    id = Column(Integer, primary_key=True, index=True)
    course_id = Column(Integer, ForeignKey("programming_courses.id"), nullable=False)
    title = Column(String(200), nullable=False)  # 章节标题
    content = Column(Text)  # Markdown 格式的教学内容
    code_example = Column(Text)  # 示例代码
    key_points = Column(JSON)  # 知识要点 ["要点1", "要点2"]
    sort_order = Column(Integer, default=0)
    estimated_time = Column(Integer, default=10)  # 预计学习时间(分钟)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # 关系
    course = relationship("ProgrammingCourse", back_populates="lessons")
    exercises = relationship("ProgrammingExercise", back_populates="lesson", order_by="ProgrammingExercise.sort_order")


class ProgrammingExercise(Base):
    """编程练习题"""
    __tablename__ = "programming_exercises"
    
    id = Column(Integer, primary_key=True, index=True)
    lesson_id = Column(Integer, ForeignKey("programming_lessons.id"), nullable=False)
    type = Column(String(20), default="code")  # choice, fill, code
    title = Column(String(200), nullable=False)  # 题目标题
    description = Column(Text)  # 题目描述
    
    # 选择题/填空题
    options = Column(JSON)  # 选项 [{"key": "A", "value": "选项内容"}, ...]
    answer = Column(String(500))  # 答案
    
    # 编程题
    initial_code = Column(Text)  # 初始代码模板
    test_cases = Column(JSON)  # 测试用例 [{"input": "", "expected": ""}, ...]
    hint = Column(Text)  # 提示
    solution = Column(Text)  # 参考答案/解析
    
    difficulty = Column(Integer, default=1)  # 难度 1-3
    points = Column(Integer, default=10)  # 分值
    sort_order = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # 关系
    lesson = relationship("ProgrammingLesson", back_populates="exercises")


class UserProgrammingProgress(Base):
    """用户学习进度"""
    __tablename__ = "user_programming_progress"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    language_id = Column(Integer, ForeignKey("programming_languages.id"), nullable=False)
    course_id = Column(Integer, ForeignKey("programming_courses.id"), nullable=True)
    lesson_id = Column(Integer, ForeignKey("programming_lessons.id"), nullable=True)
    
    status = Column(String(20), default="not_started")  # not_started, in_progress, completed
    progress_percent = Column(Integer, default=0)  # 0-100
    last_lesson_id = Column(Integer, nullable=True)  # 上次学习的章节
    study_time = Column(Integer, default=0)  # 累计学习时间(分钟)
    
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)


class UserExerciseRecord(Base):
    """用户练习记录"""
    __tablename__ = "user_exercise_records"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    exercise_id = Column(Integer, ForeignKey("programming_exercises.id"), nullable=False)
    
    user_answer = Column(Text)  # 用户答案/代码
    is_correct = Column(Boolean, default=False)
    score = Column(Integer, default=0)  # 得分
    attempts = Column(Integer, default=1)  # 尝试次数
    
    completed_at = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
