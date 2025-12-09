"""
SM2 间隔重复算法
基于 SuperMemo 2 算法实现，用于优化单词记忆
"""
from datetime import date, timedelta
from dataclasses import dataclass
from typing import Tuple


@dataclass
class SM2Result:
    """SM2 算法计算结果"""
    repetitions: int
    ease_factor: float
    interval: int
    next_review_date: date


class SM2Algorithm:
    """
    SM2 间隔重复算法
    
    算法原理：
    - 根据用户对单词的掌握程度（quality）动态调整复习间隔
    - ease_factor 代表单词的难度，越高越容易
    - repetitions 代表连续正确的次数
    - interval 代表下次复习的间隔天数
    
    Quality 评分标准 (0-5):
    - 5: 完美回答，毫不犹豫
    - 4: 正确回答，有轻微犹豫
    - 3: 正确回答，但有明显困难
    - 2: 错误回答，但看到答案后立刻想起
    - 1: 错误回答，看到答案后感觉熟悉
    - 0: 完全不记得
    """
    
    # 默认参数
    MIN_EASE_FACTOR = 1.3  # 最小难度因子
    DEFAULT_EASE_FACTOR = 2.5  # 默认难度因子
    
    def calculate(
        self,
        quality: int,
        repetitions: int = 0,
        ease_factor: float = 2.5,
        interval: int = 0
    ) -> Tuple[int, float, int]:
        """
        计算新的 SM2 参数
        
        Args:
            quality: 回答质量 (0-5)
            repetitions: 当前重复次数
            ease_factor: 当前难度因子
            interval: 当前复习间隔
            
        Returns:
            Tuple[int, float, int]: (新重复次数, 新难度因子, 新间隔天数)
        """
        # 确保 quality 在有效范围内
        quality = max(0, min(5, quality))
        
        if quality >= 3:
            # 回答正确
            if repetitions == 0:
                interval = 1
            elif repetitions == 1:
                interval = 6
            else:
                interval = round(interval * ease_factor)
            repetitions += 1
        else:
            # 回答错误，重置
            repetitions = 0
            interval = 1
        
        # 更新难度因子
        # EF' = EF + (0.1 - (5 - q) * (0.08 + (5 - q) * 0.02))
        ease_factor = ease_factor + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
        ease_factor = max(self.MIN_EASE_FACTOR, ease_factor)
        
        return repetitions, round(ease_factor, 2), interval
    
    def get_next_review_date(self, interval: int) -> date:
        """
        计算下次复习日期
        
        Args:
            interval: 间隔天数
            
        Returns:
            date: 下次复习日期
        """
        return date.today() + timedelta(days=interval)
    
    def process_review(
        self,
        quality: int,
        repetitions: int = 0,
        ease_factor: float = 2.5,
        interval: int = 0
    ) -> SM2Result:
        """
        处理一次复习，返回完整结果
        
        Args:
            quality: 回答质量 (0-5)
            repetitions: 当前重复次数
            ease_factor: 当前难度因子
            interval: 当前复习间隔
            
        Returns:
            SM2Result: 包含所有更新后参数的结果对象
        """
        new_reps, new_ef, new_interval = self.calculate(
            quality, repetitions, ease_factor, interval
        )
        
        return SM2Result(
            repetitions=new_reps,
            ease_factor=new_ef,
            interval=new_interval,
            next_review_date=self.get_next_review_date(new_interval)
        )


# 使用示例
if __name__ == "__main__":
    sm2 = SM2Algorithm()
    
    # 模拟学习一个新单词
    print("=== 模拟单词学习过程 ===")
    
    reps, ef, interval = 0, 2.5, 0
    
    # 第一次学习，回答质量为4（正确，略有犹豫）
    result = sm2.process_review(quality=4, repetitions=reps, ease_factor=ef, interval=interval)
    print(f"第1次复习(质量4): 间隔={result.interval}天, 下次复习={result.next_review_date}")
    
    # 第二次复习，回答质量为5（完美）
    result = sm2.process_review(quality=5, repetitions=result.repetitions, 
                                 ease_factor=result.ease_factor, interval=result.interval)
    print(f"第2次复习(质量5): 间隔={result.interval}天, 下次复习={result.next_review_date}")
    
    # 第三次复习，回答质量为3（正确但困难）
    result = sm2.process_review(quality=3, repetitions=result.repetitions,
                                 ease_factor=result.ease_factor, interval=result.interval)
    print(f"第3次复习(质量3): 间隔={result.interval}天, 下次复习={result.next_review_date}")
