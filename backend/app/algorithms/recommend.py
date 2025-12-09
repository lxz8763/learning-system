"""
推荐算法模块
基于内容和协同过滤的简化版推荐系统
"""
from typing import List, Dict, Any, Optional
from collections import defaultdict
import math


class RecommendEngine:
    """
    推荐引擎
    
    功能：
    1. 基于内容的推荐（按类别、难度推荐相似单词）
    2. 基于学习历史的推荐（薄弱领域推荐）
    3. 基于协同过滤的推荐（相似用户学习的内容）
    """
    
    def __init__(self):
        pass
    
    def recommend_by_weakness(
        self,
        user_records: List[Dict[str, Any]],
        all_words: List[Dict[str, Any]],
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        基于薄弱点推荐
        
        找出用户掌握较差的类别，推荐该类别的新单词
        
        Args:
            user_records: 用户学习记录
            all_words: 所有可学单词
            limit: 推荐数量
            
        Returns:
            List[Dict]: 推荐的单词列表
        """
        # 统计用户各类别的掌握情况
        category_stats = defaultdict(lambda: {"total": 0, "wrong": 0, "avg_ef": 0})
        
        for record in user_records:
            category = record.get("category", "default")
            category_stats[category]["total"] += 1
            category_stats[category]["wrong"] += record.get("wrong_count", 0)
            category_stats[category]["avg_ef"] += record.get("ease_factor", 2.5)
        
        # 计算各类别的薄弱程度
        weakness_scores = {}
        for category, stats in category_stats.items():
            if stats["total"] > 0:
                # 错误率
                error_rate = stats["wrong"] / max(stats["total"], 1)
                # 平均难度因子（越低越薄弱）
                avg_ef = stats["avg_ef"] / stats["total"]
                # 薄弱分数 = 错误率 * (1 / 难度因子)
                weakness_scores[category] = error_rate * (3 - avg_ef)
        
        # 按薄弱程度排序类别
        weak_categories = sorted(weakness_scores.items(), key=lambda x: x[1], reverse=True)
        
        # 获取用户已学习的单词ID
        learned_word_ids = {r["word_id"] for r in user_records}
        
        # 从薄弱类别中推荐新单词
        recommendations = []
        for category, _ in weak_categories:
            for word in all_words:
                if word["id"] not in learned_word_ids and word.get("category") == category:
                    recommendations.append(word)
                    if len(recommendations) >= limit:
                        return recommendations
        
        # 如果薄弱类别不够，补充其他单词
        for word in all_words:
            if word["id"] not in learned_word_ids and word not in recommendations:
                recommendations.append(word)
                if len(recommendations) >= limit:
                    break
        
        return recommendations
    
    def recommend_by_difficulty(
        self,
        user_avg_ease_factor: float,
        all_words: List[Dict[str, Any]],
        learned_word_ids: set,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        基于难度匹配推荐
        
        根据用户当前水平，推荐适合难度的单词
        
        Args:
            user_avg_ease_factor: 用户平均难度因子
            all_words: 所有单词
            learned_word_ids: 已学单词ID集合
            limit: 推荐数量
            
        Returns:
            List[Dict]: 推荐的单词列表
        """
        # 根据用户水平确定推荐难度
        # ease_factor 高 -> 用户水平高 -> 推荐更难的单词
        if user_avg_ease_factor >= 2.5:
            target_difficulty = 4  # 推荐较难单词
        elif user_avg_ease_factor >= 2.0:
            target_difficulty = 3
        elif user_avg_ease_factor >= 1.5:
            target_difficulty = 2
        else:
            target_difficulty = 1  # 推荐简单单词
        
        # 筛选未学习且难度匹配的单词
        candidates = []
        for word in all_words:
            if word["id"] not in learned_word_ids:
                diff = abs(word.get("difficulty", 1) - target_difficulty)
                candidates.append((word, diff))
        
        # 按难度差异排序
        candidates.sort(key=lambda x: x[1])
        
        return [word for word, _ in candidates[:limit]]
    
    def calculate_similarity(
        self,
        user1_records: List[Dict[str, Any]],
        user2_records: List[Dict[str, Any]]
    ) -> float:
        """
        计算两个用户的相似度（余弦相似度）
        
        Args:
            user1_records: 用户1的学习记录
            user2_records: 用户2的学习记录
            
        Returns:
            float: 相似度 (0-1)
        """
        # 构建用户-单词评分向量
        user1_words = {r["word_id"]: r.get("ease_factor", 2.5) for r in user1_records}
        user2_words = {r["word_id"]: r.get("ease_factor", 2.5) for r in user2_records}
        
        # 找出共同学习的单词
        common_words = set(user1_words.keys()) & set(user2_words.keys())
        
        if not common_words:
            return 0.0
        
        # 计算余弦相似度
        dot_product = sum(user1_words[w] * user2_words[w] for w in common_words)
        norm1 = math.sqrt(sum(v ** 2 for v in user1_words.values()))
        norm2 = math.sqrt(sum(v ** 2 for v in user2_words.values()))
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot_product / (norm1 * norm2)
    
    def collaborative_recommend(
        self,
        current_user_records: List[Dict[str, Any]],
        all_users_records: Dict[int, List[Dict[str, Any]]],
        all_words: List[Dict[str, Any]],
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        协同过滤推荐
        
        找到相似用户，推荐他们学过但当前用户没学过的单词
        
        Args:
            current_user_records: 当前用户的学习记录
            all_users_records: 所有用户的学习记录 {user_id: records}
            all_words: 所有单词
            limit: 推荐数量
            
        Returns:
            List[Dict]: 推荐的单词列表
        """
        current_word_ids = {r["word_id"] for r in current_user_records}
        
        # 计算与其他用户的相似度
        similarities = []
        for user_id, records in all_users_records.items():
            sim = self.calculate_similarity(current_user_records, records)
            if sim > 0.3:  # 只考虑相似度大于0.3的用户
                similarities.append((user_id, records, sim))
        
        # 按相似度排序
        similarities.sort(key=lambda x: x[2], reverse=True)
        
        # 收集推荐候选
        word_scores = defaultdict(float)
        for user_id, records, sim in similarities[:10]:  # 取Top 10相似用户
            for record in records:
                word_id = record["word_id"]
                if word_id not in current_word_ids:
                    # 分数 = 相似度 * 该用户对该单词的掌握度
                    word_scores[word_id] += sim * record.get("ease_factor", 2.5)
        
        # 排序并返回
        sorted_words = sorted(word_scores.items(), key=lambda x: x[1], reverse=True)
        
        # 转换为单词对象
        word_map = {w["id"]: w for w in all_words}
        recommendations = []
        for word_id, _ in sorted_words[:limit]:
            if word_id in word_map:
                recommendations.append(word_map[word_id])
        
        return recommendations


# 使用示例
if __name__ == "__main__":
    engine = RecommendEngine()
    
    # 模拟数据
    user_records = [
        {"word_id": 1, "category": "CET4", "wrong_count": 3, "ease_factor": 1.8},
        {"word_id": 2, "category": "CET4", "wrong_count": 1, "ease_factor": 2.2},
        {"word_id": 3, "category": "CET6", "wrong_count": 0, "ease_factor": 2.8},
    ]
    
    all_words = [
        {"id": 1, "word": "apple", "category": "CET4", "difficulty": 1},
        {"id": 2, "word": "banana", "category": "CET4", "difficulty": 1},
        {"id": 3, "word": "sophisticated", "category": "CET6", "difficulty": 4},
        {"id": 4, "word": "elaborate", "category": "CET4", "difficulty": 3},
        {"id": 5, "word": "comprehensive", "category": "CET4", "difficulty": 3},
    ]
    
    print("=== 基于薄弱点的推荐 ===")
    recommendations = engine.recommend_by_weakness(user_records, all_words, limit=3)
    for word in recommendations:
        print(f"推荐: {word['word']} (类别: {word['category']})")
