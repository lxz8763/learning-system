"""
词库导入脚本
从 dict-master 词库导入 CET4/CET6 单词到数据库
"""
import json
import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from app.core.database import engine, SessionLocal, Base

# 导入所有模型以确保表被创建
from app.models.user import User
from app.models.word import Word, UserWordRecord
from app.models.learning import DailyTask, TodoItem
from app.models.note import Note

# 确保表已创建
Base.metadata.create_all(bind=engine)


def replace_french_chars(text: str) -> str:
    """替换法语字符为英语字符"""
    if not text:
        return text
    fr_en = [
        ['é', 'e'], ['ê', 'e'], ['è', 'e'], ['ë', 'e'],
        ['à', 'a'], ['â', 'a'], ['ç', 'c'], ['î', 'i'],
        ['ï', 'i'], ['ô', 'o'], ['ù', 'u'], ['û', 'u'],
        ['ü', 'u'], ['ÿ', 'y']
    ]
    for pair in fr_en:
        text = text.replace(pair[0], pair[1])
    return text


def parse_word_data(word_obj: dict, book_id: str, book_name: str) -> dict:
    """解析单词数据"""
    content = word_obj.get('content', {}).get('word', {}).get('content', {})
    
    # 基本信息
    word = replace_french_chars(word_obj.get('headWord', ''))
    word_rank = word_obj.get('wordRank', 0)
    
    # 音标
    uk_phonetic = content.get('ukphone', '')
    us_phonetic = content.get('usphone', '')
    
    # 释义
    translations = content.get('trans', [])
    definition = ''
    definition_cn = ''
    if translations:
        trans = translations[0]
        definition_cn = trans.get('tranCn', '')
        definition = trans.get('tranOther', '')
    
    # 例句
    sentences = content.get('sentence', {}).get('sentences', [])
    example_sentence = ''
    example_translation = ''
    if sentences:
        example_sentence = sentences[0].get('sContent', '')
        example_translation = sentences[0].get('sCn', '')
    
    # 短语
    phrases = content.get('phrase', {}).get('phrases', [])
    phrases_text = ''
    if phrases:
        phrases_list = [f"{p.get('pContent', '')}: {p.get('pCn', '')}" for p in phrases[:3]]
        phrases_text = '\n'.join(phrases_list)
    
    # 同义词
    synos = content.get('syno', {}).get('synos', [])
    synonyms = ''
    if synos:
        syn_words = []
        for syno in synos:
            hwds = syno.get('hwds', [])
            syn_words.extend([h.get('w', '') for h in hwds])
        synonyms = ', '.join(syn_words[:5])
    
    return {
        'word': word,
        'uk_phonetic': uk_phonetic,
        'us_phonetic': us_phonetic,
        'definition': definition,
        'definition_cn': definition_cn,
        'example_sentence': example_sentence,
        'example_translation': example_translation,
        'book_id': book_id,
        'book_name': book_name,
        'word_rank': word_rank,
        'difficulty': get_difficulty(book_id),
        'tags': get_tags(book_id),
        'phrases': phrases_text,
        'synonyms': synonyms,
    }


def get_difficulty(book_id: str) -> int:
    """根据词库ID确定难度等级"""
    if 'CET4' in book_id:
        return 1  # 四级
    elif 'CET6' in book_id:
        return 2  # 六级
    elif 'KaoYan' in book_id:
        return 3  # 考研
    elif 'GRE' in book_id or 'TOEFL' in book_id:
        return 4  # 高级
    return 1


def get_tags(book_id: str) -> str:
    """根据词库ID生成标签"""
    tags = []
    if 'CET4' in book_id:
        tags.append('CET4')
        tags.append('四级')
    if 'CET6' in book_id:
        tags.append('CET6')
        tags.append('六级')
    if 'KaoYan' in book_id:
        tags.append('考研')
    if 'luan' in book_id:
        tags.append('核心词')
    return ','.join(tags)


def import_from_json(json_path: str, book_id: str, book_name: str, db: Session):
    """从JSON文件导入单词"""
    print(f"\n📚 正在导入: {book_name} ({json_path})")
    
    with open(json_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # JSON文件是多个对象连接的格式，需要特殊处理
    # 按 }{ 分割并重新构造
    words_data = []
    
    # 尝试作为JSON数组解析
    try:
        if content.strip().startswith('['):
            words_data = json.loads(content)
        else:
            # 处理连续的JSON对象格式
            # 在 }{ 之间添加逗号
            content = content.replace('}\n{', '},{').replace('}{', '},{')
            content = '[' + content + ']'
            words_data = json.loads(content)
    except json.JSONDecodeError as e:
        print(f"   ❌ JSON解析错误: {e}")
        return 0
    
    imported = 0
    skipped = 0
    
    for word_obj in words_data:
        try:
            word_data = parse_word_data(word_obj, book_id, book_name)
            
            # 检查单词是否已存在
            existing = db.query(Word).filter(
                Word.word == word_data['word'],
                Word.book_id == word_data['book_id']
            ).first()
            
            if existing:
                skipped += 1
                continue
            
            # 创建新单词
            new_word = Word(**word_data)
            db.add(new_word)
            imported += 1
            
            # 每100个提交一次
            if imported % 100 == 0:
                db.commit()
                print(f"   ✓ 已导入 {imported} 个单词...")
                
        except Exception as e:
            print(f"   ⚠ 导入单词失败: {word_obj.get('headWord', 'unknown')} - {e}")
            continue
    
    db.commit()
    print(f"   ✅ 完成! 导入 {imported} 个, 跳过 {skipped} 个重复")
    return imported


def main():
    """主函数"""
    print("=" * 50)
    print("🚀 开始导入词库数据")
    print("=" * 50)
    
    # 词库配置
    dict_base = "/Users/liuxiaozhou/system_app/dict-master/book"
    
    word_books = [
        {
            'path': f'{dict_base}/cet4_core/CET4luan_1.json',
            'book_id': 'CET4luan_1',
            'book_name': '四级真题核心词'
        },
        {
            'path': f'{dict_base}/cet6_core/CET6luan_1.json',
            'book_id': 'CET6luan_1', 
            'book_name': '六级真题核心词'
        },
        {
            'path': f'{dict_base}/cet4_temp/CET4_3.json',
            'book_id': 'CET4_3',
            'book_name': '新东方四级词汇'
        },
    ]
    
    db = SessionLocal()
    total_imported = 0
    
    try:
        for book in word_books:
            if os.path.exists(book['path']):
                count = import_from_json(
                    book['path'],
                    book['book_id'],
                    book['book_name'],
                    db
                )
                total_imported += count
            else:
                print(f"⚠ 文件不存在: {book['path']}")
        
        print("\n" + "=" * 50)
        print(f"🎉 导入完成! 共导入 {total_imported} 个单词")
        print("=" * 50)
        
        # 统计信息
        total = db.query(Word).count()
        cet4_count = db.query(Word).filter(Word.tags.contains('CET4')).count()
        cet6_count = db.query(Word).filter(Word.tags.contains('CET6')).count()
        
        print(f"\n📊 数据库统计:")
        print(f"   - 总单词数: {total}")
        print(f"   - 四级词汇: {cet4_count}")
        print(f"   - 六级词汇: {cet6_count}")
        
    finally:
        db.close()


if __name__ == '__main__':
    main()
