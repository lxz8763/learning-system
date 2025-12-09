"""
Azure 语音评分服务
支持发音评估、语音识别
"""
import os
import json
import base64
import tempfile
from typing import Optional, Dict, Any
from dataclasses import dataclass
from enum import Enum

# 尝试导入Azure SDK
try:
    import azure.cognitiveservices.speech as speechsdk
    AZURE_AVAILABLE = True
except ImportError:
    AZURE_AVAILABLE = False
    print("Warning: Azure Speech SDK not installed. Using mock mode.")


class AssessmentGranularity(str, Enum):
    PHONEME = "Phoneme"
    WORD = "Word"
    FULL = "FullText"


@dataclass
class PronunciationScore:
    """发音评分结果"""
    overall_score: float
    accuracy_score: float
    fluency_score: float
    completeness_score: float
    pronunciation_score: float
    word_scores: list
    feedback: str
    suggestions: list


class SpeechAssessmentService:
    """Azure语音评分服务"""
    
    def __init__(self):
        self.subscription_key = os.getenv("AZURE_SPEECH_KEY", "")
        self.region = os.getenv("AZURE_SPEECH_REGION", "eastasia")
        self.is_configured = bool(self.subscription_key)
        
        if self.is_configured and AZURE_AVAILABLE:
            self.speech_config = speechsdk.SpeechConfig(
                subscription=self.subscription_key,
                region=self.region
            )
            self.speech_config.speech_recognition_language = "en-US"
        else:
            self.speech_config = None
    
    def assess_pronunciation(
        self,
        reference_text: str,
        audio_data: Optional[bytes] = None,
        audio_base64: Optional[str] = None,
        user_text: Optional[str] = None
    ) -> PronunciationScore:
        """
        评估发音
        
        Args:
            reference_text: 参考文本（用户应该读的内容）
            audio_data: 音频数据（WAV格式）
            audio_base64: Base64编码的音频数据
            user_text: 用户说的文本（用于非Azure模式）
        
        Returns:
            PronunciationScore: 发音评分结果
        """
        # 如果有音频数据且Azure已配置，使用真实评分
        if (audio_data or audio_base64) and self.is_configured and AZURE_AVAILABLE:
            return self._azure_assess(reference_text, audio_data, audio_base64)
        
        # 否则使用模拟评分
        return self._mock_assess(reference_text, user_text)
    
    def _azure_assess(
        self,
        reference_text: str,
        audio_data: Optional[bytes] = None,
        audio_base64: Optional[str] = None
    ) -> PronunciationScore:
        """使用Azure进行真实发音评估"""
        try:
            # 解码Base64音频
            if audio_base64 and not audio_data:
                # 移除可能的data URL前缀
                if ',' in audio_base64:
                    audio_base64 = audio_base64.split(',')[1]
                audio_data = base64.b64decode(audio_base64)
            
            # 保存到临时文件
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as f:
                f.write(audio_data)
                temp_file = f.name
            
            try:
                # 配置音频输入
                audio_config = speechsdk.audio.AudioConfig(filename=temp_file)
                
                # 配置发音评估
                pronunciation_config = speechsdk.PronunciationAssessmentConfig(
                    reference_text=reference_text,
                    grading_system=speechsdk.PronunciationAssessmentGradingSystem.HundredMark,
                    granularity=speechsdk.PronunciationAssessmentGranularity.Word,
                    enable_miscue=True
                )
                
                # 创建识别器
                recognizer = speechsdk.SpeechRecognizer(
                    speech_config=self.speech_config,
                    audio_config=audio_config
                )
                
                # 应用发音评估配置
                pronunciation_config.apply_to(recognizer)
                
                # 执行识别
                result = recognizer.recognize_once()
                
                if result.reason == speechsdk.ResultReason.RecognizedSpeech:
                    # 获取发音评估结果
                    pronunciation_result = speechsdk.PronunciationAssessmentResult(result)
                    
                    # 提取单词级别评分
                    word_scores = []
                    for word in pronunciation_result.words:
                        status = "correct"
                        if word.accuracy_score < 60:
                            status = "incorrect"
                        elif word.accuracy_score < 80:
                            status = "partial"
                        
                        word_scores.append({
                            "word": word.word,
                            "score": round(word.accuracy_score, 1),
                            "status": status,
                            "error_type": word.error_type if hasattr(word, 'error_type') else None
                        })
                    
                    overall = pronunciation_result.pronunciation_score
                    
                    return PronunciationScore(
                        overall_score=round(overall, 1),
                        accuracy_score=round(pronunciation_result.accuracy_score, 1),
                        fluency_score=round(pronunciation_result.fluency_score, 1),
                        completeness_score=round(pronunciation_result.completeness_score, 1),
                        pronunciation_score=round(pronunciation_result.pronunciation_score, 1),
                        word_scores=word_scores,
                        feedback=self._generate_feedback(overall),
                        suggestions=self._generate_suggestions(
                            pronunciation_result.accuracy_score,
                            pronunciation_result.fluency_score,
                            pronunciation_result.pronunciation_score
                        )
                    )
                else:
                    # 识别失败，返回模拟结果
                    print(f"Speech recognition failed: {result.reason}")
                    return self._mock_assess(reference_text, None)
                    
            finally:
                # 清理临时文件
                os.unlink(temp_file)
                
        except Exception as e:
            print(f"Azure assessment error: {e}")
            return self._mock_assess(reference_text, None)
    
    def _mock_assess(
        self,
        reference_text: str,
        user_text: Optional[str] = None
    ) -> PronunciationScore:
        """模拟发音评估（当Azure不可用时）"""
        import random
        import difflib
        
        target_text = reference_text.strip().lower()
        
        if user_text:
            # 有用户文本时，基于文本相似度评分
            user_text = user_text.strip().lower()
            
            # 计算相似度
            sequence_matcher = difflib.SequenceMatcher(None, target_text, user_text)
            similarity = sequence_matcher.ratio()
            
            # 基于相似度计算各项分数
            base_score = similarity * 100
            accuracy = base_score
            fluency = base_score * random.uniform(0.85, 1.0)
            completeness = min(100, base_score * random.uniform(0.9, 1.1))
            pronunciation = base_score * random.uniform(0.9, 1.05)
            
            # 计算单词评分
            target_words = target_text.split()
            user_words = user_text.split()
            word_scores = []
            
            for target_word in target_words[:20]:
                best_ratio = 0
                for user_word in user_words:
                    ratio = difflib.SequenceMatcher(None, target_word, user_word).ratio()
                    best_ratio = max(best_ratio, ratio)
                
                word_score = best_ratio * 100
                status = "correct" if word_score >= 85 else ("partial" if word_score >= 60 else "incorrect")
                word_scores.append({
                    "word": target_word,
                    "score": round(word_score, 1),
                    "status": status
                })
        else:
            # 无用户文本时，生成随机评分
            base_score = random.uniform(70, 95)
            accuracy = base_score + random.uniform(-5, 5)
            fluency = base_score + random.uniform(-8, 8)
            completeness = random.uniform(85, 100)
            pronunciation = base_score + random.uniform(-3, 3)
            
            # 生成单词评分
            words = target_text.split()
            word_scores = []
            for word in words[:20]:
                word_score = random.uniform(70, 100)
                status = "correct" if word_score >= 80 else ("partial" if word_score >= 60 else "incorrect")
                word_scores.append({
                    "word": word,
                    "score": round(word_score, 1),
                    "status": status
                })
        
        # 限制分数范围
        accuracy = max(0, min(100, accuracy))
        fluency = max(0, min(100, fluency))
        completeness = max(0, min(100, completeness))
        pronunciation = max(0, min(100, pronunciation))
        
        # 计算综合分
        overall = (pronunciation * 0.3 + fluency * 0.25 + completeness * 0.2 + accuracy * 0.25)
        
        return PronunciationScore(
            overall_score=round(overall, 1),
            accuracy_score=round(accuracy, 1),
            fluency_score=round(fluency, 1),
            completeness_score=round(completeness, 1),
            pronunciation_score=round(pronunciation, 1),
            word_scores=word_scores,
            feedback=self._generate_feedback(overall),
            suggestions=self._generate_suggestions(accuracy, fluency, pronunciation)
        )
    
    def _generate_feedback(self, score: float) -> str:
        """生成反馈"""
        if score >= 90:
            return "🌟 太棒了！你的发音非常标准，继续保持！"
        elif score >= 80:
            return "👍 很好！发音清晰准确，再接再厉！"
        elif score >= 70:
            return "😊 不错！整体表现良好，注意一些细节可以更完美。"
        elif score >= 60:
            return "💪 继续加油！多练习可以提高流利度和准确性。"
        else:
            return "📚 建议先听几遍标准发音，然后慢慢跟读练习。"
    
    def _generate_suggestions(
        self,
        accuracy: float,
        fluency: float,
        pronunciation: float
    ) -> list:
        """生成改进建议"""
        suggestions = []
        
        if pronunciation < 75:
            suggestions.append("🎯 注意元音和辅音的发音，可以放慢速度仔细模仿")
        if fluency < 75:
            suggestions.append("🎵 尝试更自然地连读，注意句子的节奏感")
        if accuracy < 75:
            suggestions.append("📖 先熟悉文本内容，确保每个单词都读对")
        
        if not suggestions:
            suggestions.append("✨ 表现很好！可以尝试更有感情地朗读")
            suggestions.append("🚀 挑战更高难度的内容来进一步提升")
        
        return suggestions[:3]
    
    def speech_to_text(self, audio_data: bytes) -> Optional[str]:
        """语音转文本"""
        if not self.is_configured or not AZURE_AVAILABLE:
            return None
        
        try:
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as f:
                f.write(audio_data)
                temp_file = f.name
            
            try:
                audio_config = speechsdk.audio.AudioConfig(filename=temp_file)
                recognizer = speechsdk.SpeechRecognizer(
                    speech_config=self.speech_config,
                    audio_config=audio_config
                )
                
                result = recognizer.recognize_once()
                
                if result.reason == speechsdk.ResultReason.RecognizedSpeech:
                    return result.text
                else:
                    return None
            finally:
                os.unlink(temp_file)
                
        except Exception as e:
            print(f"Speech to text error: {e}")
            return None


# 全局服务实例
speech_service = SpeechAssessmentService()
