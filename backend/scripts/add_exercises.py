"""
添加更多练习题
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import SessionLocal
from app.models.programming import (
    ProgrammingLanguage,
    ProgrammingCourse,
    ProgrammingLesson,
    ProgrammingExercise
)


def add_exercises(db):
    """为各章节添加练习题"""
    
    # 获取所有章节
    lessons = db.query(ProgrammingLesson).all()
    
    exercises_data = {
        # Python相关练习
        "Hello World": [
            {
                "type": "choice",
                "title": "Python输出函数是什么？",
                "options": [
                    {"key": "A", "value": "echo()"},
                    {"key": "B", "value": "print()"},
                    {"key": "C", "value": "write()"},
                    {"key": "D", "value": "output()"}
                ],
                "answer": "B",
                "solution": "Python使用print()函数输出内容到控制台",
                "difficulty": 1,
                "points": 10
            },
            {
                "type": "fill",
                "title": "Python程序文件的扩展名是？",
                "description": "请填写文件扩展名（不含点号）",
                "answer": "py",
                "solution": "Python程序文件使用.py扩展名",
                "difficulty": 1,
                "points": 10
            }
        ],
        "变量与数据类型": [
            {
                "type": "choice",
                "title": "下列哪个是Python的布尔值？",
                "options": [
                    {"key": "A", "value": "TRUE"},
                    {"key": "B", "value": "true"},
                    {"key": "C", "value": "True"},
                    {"key": "D", "value": "1"}
                ],
                "answer": "C",
                "solution": "Python中布尔值是True和False（首字母大写）",
                "difficulty": 1,
                "points": 10
            },
            {
                "type": "choice",
                "title": "type(3.14)的结果是什么？",
                "options": [
                    {"key": "A", "value": "int"},
                    {"key": "B", "value": "float"},
                    {"key": "C", "value": "double"},
                    {"key": "D", "value": "number"}
                ],
                "answer": "B",
                "solution": "3.14是浮点数，Python中浮点数类型是float",
                "difficulty": 1,
                "points": 10
            }
        ],
        "条件与循环": [
            {
                "type": "choice",
                "title": "for i in range(5)会循环几次？",
                "options": [
                    {"key": "A", "value": "4次"},
                    {"key": "B", "value": "5次"},
                    {"key": "C", "value": "6次"},
                    {"key": "D", "value": "无限次"}
                ],
                "answer": "B",
                "solution": "range(5)生成0,1,2,3,4共5个数，所以循环5次",
                "difficulty": 1,
                "points": 10
            },
            {
                "type": "fill",
                "title": "跳过本次循环使用什么关键字？",
                "answer": "continue",
                "solution": "continue跳过本次循环，break跳出整个循环",
                "difficulty": 2,
                "points": 15
            }
        ],
        "Lambda表达式": [
            {
                "type": "choice",
                "title": "lambda x: x*2 是什么意思？",
                "options": [
                    {"key": "A", "value": "定义一个名为x的函数"},
                    {"key": "B", "value": "将x乘以2"},
                    {"key": "C", "value": "定义一个接收参数x并返回x*2的匿名函数"},
                    {"key": "D", "value": "循环2次"}
                ],
                "answer": "C",
                "solution": "lambda创建匿名函数，冒号前是参数，冒号后是返回值表达式",
                "difficulty": 2,
                "points": 15
            }
        ],
        "模块与包": [
            {
                "type": "fill",
                "title": "导入模块使用什么关键字？",
                "answer": "import",
                "solution": "使用import关键字导入模块，如import math",
                "difficulty": 1,
                "points": 10
            },
            {
                "type": "choice",
                "title": "from math import sqrt的作用是？",
                "options": [
                    {"key": "A", "value": "导入math模块的所有函数"},
                    {"key": "B", "value": "只导入math模块的sqrt函数"},
                    {"key": "C", "value": "创建math模块"},
                    {"key": "D", "value": "删除sqrt函数"}
                ],
                "answer": "B",
                "solution": "from...import语法可以只导入模块中的特定内容",
                "difficulty": 1,
                "points": 10
            }
        ],
        "字典(Dict)": [
            {
                "type": "choice",
                "title": "字典使用什么符号创建？",
                "options": [
                    {"key": "A", "value": "[]"},
                    {"key": "B", "value": "()"},
                    {"key": "C", "value": "{}"},
                    {"key": "D", "value": "<>"}
                ],
                "answer": "C",
                "solution": "字典使用花括号{}创建，如{'name': '小明'}",
                "difficulty": 1,
                "points": 10
            },
            {
                "type": "fill",
                "title": "获取字典所有键的方法是？",
                "description": "如 d.___() 返回所有键",
                "answer": "keys",
                "solution": "dict.keys()返回字典的所有键",
                "difficulty": 2,
                "points": 15
            }
        ],
        "元组与集合": [
            {
                "type": "choice",
                "title": "元组和列表的主要区别是？",
                "options": [
                    {"key": "A", "value": "元组用圆括号，列表用方括号"},
                    {"key": "B", "value": "元组不可变，列表可变"},
                    {"key": "C", "value": "以上都是"},
                    {"key": "D", "value": "没有区别"}
                ],
                "answer": "C",
                "solution": "元组用()创建且不可修改，列表用[]创建可以修改",
                "difficulty": 2,
                "points": 15
            },
            {
                "type": "choice",
                "title": "集合的特点是？",
                "options": [
                    {"key": "A", "value": "有序可重复"},
                    {"key": "B", "value": "有序不重复"},
                    {"key": "C", "value": "无序可重复"},
                    {"key": "D", "value": "无序不重复"}
                ],
                "answer": "D",
                "solution": "集合是无序的，且元素不能重复",
                "difficulty": 2,
                "points": 15
            }
        ],
        # C语言相关练习
        "第一个C程序": [
            {
                "type": "choice",
                "title": "C程序的入口函数是？",
                "options": [
                    {"key": "A", "value": "start()"},
                    {"key": "B", "value": "begin()"},
                    {"key": "C", "value": "main()"},
                    {"key": "D", "value": "init()"}
                ],
                "answer": "C",
                "solution": "C程序从main()函数开始执行",
                "difficulty": 1,
                "points": 10
            },
            {
                "type": "fill",
                "title": "C语言输出函数是？",
                "description": "用于在控制台输出的函数名",
                "answer": "printf",
                "solution": "printf是C语言标准输出函数",
                "difficulty": 1,
                "points": 10
            }
        ],
        "运算符与表达式": [
            {
                "type": "choice",
                "title": "C语言中 10/3 的结果是？",
                "options": [
                    {"key": "A", "value": "3.33"},
                    {"key": "B", "value": "3"},
                    {"key": "C", "value": "4"},
                    {"key": "D", "value": "3.0"}
                ],
                "answer": "B",
                "solution": "C语言整数除法会截断小数部分，10/3=3",
                "difficulty": 2,
                "points": 15
            },
            {
                "type": "choice",
                "title": "i++和++i的区别是？",
                "options": [
                    {"key": "A", "value": "没有区别"},
                    {"key": "B", "value": "i++先用后加，++i先加后用"},
                    {"key": "C", "value": "i++先加后用，++i先用后加"},
                    {"key": "D", "value": "只能用++i"}
                ],
                "answer": "B",
                "solution": "i++先返回原值再自增，++i先自增再返回新值",
                "difficulty": 2,
                "points": 15
            }
        ],
        "条件语句": [
            {
                "type": "fill",
                "title": "switch语句中用什么跳出分支？",
                "answer": "break",
                "solution": "switch的case后需要break跳出，否则会继续执行下一个case",
                "difficulty": 1,
                "points": 10
            }
        ],
        "循环语句": [
            {
                "type": "choice",
                "title": "do-while和while的区别是？",
                "options": [
                    {"key": "A", "value": "没有区别"},
                    {"key": "B", "value": "do-while至少执行一次"},
                    {"key": "C", "value": "while至少执行一次"},
                    {"key": "D", "value": "do-while不能用break"}
                ],
                "answer": "B",
                "solution": "do-while先执行后判断，所以至少执行一次",
                "difficulty": 2,
                "points": 15
            }
        ],
        "指针基础": [
            {
                "type": "choice",
                "title": "&num的含义是？",
                "options": [
                    {"key": "A", "value": "num的值"},
                    {"key": "B", "value": "num的地址"},
                    {"key": "C", "value": "num的引用"},
                    {"key": "D", "value": "num与某值做与运算"}
                ],
                "answer": "B",
                "solution": "&是取地址运算符，&num返回变量num的内存地址",
                "difficulty": 2,
                "points": 15
            },
            {
                "type": "choice",
                "title": "*ptr的含义是？（ptr是指针）",
                "options": [
                    {"key": "A", "value": "ptr的地址"},
                    {"key": "B", "value": "ptr乘法"},
                    {"key": "C", "value": "ptr指向的值"},
                    {"key": "D", "value": "ptr的大小"}
                ],
                "answer": "C",
                "solution": "*是解引用运算符，*ptr获取指针指向的值",
                "difficulty": 2,
                "points": 15
            }
        ],
        # Java相关练习
        "Java环境与第一个程序": [
            {
                "type": "fill",
                "title": "Java源文件的扩展名是？",
                "description": "不含点号",
                "answer": "java",
                "solution": "Java源代码文件使用.java扩展名",
                "difficulty": 1,
                "points": 10
            },
            {
                "type": "choice",
                "title": "Java程序编译后生成什么文件？",
                "options": [
                    {"key": "A", "value": ".exe文件"},
                    {"key": "B", "value": ".class文件"},
                    {"key": "C", "value": ".obj文件"},
                    {"key": "D", "value": ".out文件"}
                ],
                "answer": "B",
                "solution": "Java编译器javac将.java文件编译成.class字节码文件",
                "difficulty": 1,
                "points": 10
            }
        ],
        "面向对象基础": [
            {
                "type": "choice",
                "title": "创建对象使用什么关键字？",
                "options": [
                    {"key": "A", "value": "create"},
                    {"key": "B", "value": "new"},
                    {"key": "C", "value": "make"},
                    {"key": "D", "value": "object"}
                ],
                "answer": "B",
                "solution": "Java使用new关键字创建对象，如 new Student()",
                "difficulty": 1,
                "points": 10
            },
            {
                "type": "fill",
                "title": "Java中表示私有访问的关键字是？",
                "answer": "private",
                "solution": "private表示私有，只能在类内部访问",
                "difficulty": 1,
                "points": 10
            }
        ],
        # C++相关练习
        "C++入门": [
            {
                "type": "choice",
                "title": "C++输出使用什么？",
                "options": [
                    {"key": "A", "value": "printf"},
                    {"key": "B", "value": "cout"},
                    {"key": "C", "value": "print"},
                    {"key": "D", "value": "write"}
                ],
                "answer": "B",
                "solution": "C++使用cout进行标准输出，配合<<运算符",
                "difficulty": 1,
                "points": 10
            }
        ],
        "函数": [
            {
                "type": "choice",
                "title": "C++函数重载是什么？",
                "options": [
                    {"key": "A", "value": "函数名相同，参数也相同"},
                    {"key": "B", "value": "函数名相同，参数列表不同"},
                    {"key": "C", "value": "函数名不同，参数相同"},
                    {"key": "D", "value": "不能重载"}
                ],
                "answer": "B",
                "solution": "函数重载允许同名函数有不同的参数列表",
                "difficulty": 2,
                "points": 15
            },
            {
                "type": "fill",
                "title": "C++中传递引用使用什么符号？",
                "answer": "&",
                "solution": "在参数类型后加&表示引用传递，如void func(int &x)",
                "difficulty": 2,
                "points": 15
            }
        ],
        "类与对象": [
            {
                "type": "choice",
                "title": "C++析构函数的特征是？",
                "options": [
                    {"key": "A", "value": "函数名与类名相同"},
                    {"key": "B", "value": "函数名是类名前加~"},
                    {"key": "C", "value": "函数名是destroy"},
                    {"key": "D", "value": "没有析构函数"}
                ],
                "answer": "B",
                "solution": "析构函数名是类名前加波浪号~，如~Student()",
                "difficulty": 2,
                "points": 15
            }
        ]
    }
    
    added_count = 0
    for lesson in lessons:
        if lesson.title in exercises_data:
            exercises = exercises_data[lesson.title]
            for i, ex_data in enumerate(exercises):
                # 检查是否已存在
                existing = db.query(ProgrammingExercise).filter(
                    ProgrammingExercise.lesson_id == lesson.id,
                    ProgrammingExercise.title == ex_data["title"]
                ).first()
                
                if not existing:
                    # 获取当前最大排序
                    max_order = db.query(ProgrammingExercise).filter(
                        ProgrammingExercise.lesson_id == lesson.id
                    ).count()
                    
                    ex_data["sort_order"] = max_order + i + 1
                    exercise = ProgrammingExercise(lesson_id=lesson.id, **ex_data)
                    db.add(exercise)
                    added_count += 1
    
    print(f"✅ 添加了 {added_count} 道练习题")
    return added_count


def main():
    db = SessionLocal()
    try:
        print("开始添加练习题...\n")
        
        add_exercises(db)
        
        db.commit()
        
        # 统计
        total = db.query(ProgrammingExercise).count()
        print(f"\n📝 总练习题数: {total}")
        
    except Exception as e:
        db.rollback()
        print(f"❌ 添加失败: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    main()
