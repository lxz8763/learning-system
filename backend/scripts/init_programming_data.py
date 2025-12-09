"""
初始化编程学习课程数据
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import SessionLocal, init_db
from app.models.programming import (
    ProgrammingLanguage,
    ProgrammingCourse,
    ProgrammingLesson,
    ProgrammingExercise
)


def init_programming_data():
    """初始化编程学习数据"""
    db = SessionLocal()
    
    try:
        # 检查是否已有数据
        if db.query(ProgrammingLanguage).first():
            print("编程学习数据已存在，跳过初始化")
            return
        
        print("开始初始化编程学习数据...")
        
        # ==================== 创建编程语言 ====================
        languages = [
            {
                "name": "Python",
                "slug": "python",
                "icon": "🐍",
                "color": "#3776ab",
                "description": "Python 是一门简洁优雅的编程语言，非常适合初学者入门。它广泛应用于数据分析、人工智能、Web开发等领域。",
                "difficulty": 1,
                "sort_order": 1
            },
            {
                "name": "C语言",
                "slug": "c",
                "icon": "🔷",
                "color": "#555555",
                "description": "C语言是计算机科学的基础语言，学习C语言可以深入理解计算机的工作原理，是学习其他语言的良好基础。",
                "difficulty": 3,
                "sort_order": 2
            },
            {
                "name": "C++",
                "slug": "cpp",
                "icon": "🔶",
                "color": "#00599c",
                "description": "C++ 是在C语言基础上扩展的面向对象编程语言，广泛用于系统软件、游戏开发、高性能计算等领域。",
                "difficulty": 4,
                "sort_order": 3
            },
            {
                "name": "Java",
                "slug": "java",
                "icon": "☕",
                "color": "#f89820",
                "description": "Java 是一门企业级编程语言，以其跨平台特性和强大的生态系统著称，广泛应用于企业应用和Android开发。",
                "difficulty": 3,
                "sort_order": 4
            }
        ]
        
        lang_objects = {}
        for lang_data in languages:
            lang = ProgrammingLanguage(**lang_data)
            db.add(lang)
            db.flush()
            lang_objects[lang_data["slug"]] = lang
            print(f"  创建语言: {lang_data['name']}")
        
        # ==================== Python 课程 ====================
        python = lang_objects["python"]
        
        # Python 入门课程
        python_beginner = ProgrammingCourse(
            language_id=python.id,
            title="Python 入门：从零开始",
            description="零基础学习Python，掌握编程的基本概念和Python语法基础",
            level="beginner",
            level_name="入门",
            icon="🚀",
            sort_order=1
        )
        db.add(python_beginner)
        db.flush()
        
        # Python 入门课程的章节
        python_beginner_lessons = [
            {
                "title": "认识Python",
                "content": """# 认识 Python

## 什么是 Python？

Python 是一门高级编程语言，由 Guido van Rossum 于 1991 年创建。

## Python 的特点

- **简洁易读**：Python 代码接近自然语言，易于学习
- **功能强大**：丰富的标准库和第三方库
- **跨平台**：可在 Windows、Mac、Linux 上运行
- **应用广泛**：Web开发、数据分析、人工智能、自动化脚本等

## Python 能做什么？

1. 🌐 **Web 开发**：Django、Flask 框架
2. 📊 **数据分析**：Pandas、NumPy
3. 🤖 **人工智能**：TensorFlow、PyTorch
4. 🎮 **游戏开发**：Pygame
5. 📝 **自动化脚本**：办公自动化、爬虫
""",
                "code_example": """# 这是你的第一个 Python 程序
print("Hello, World!")

# Python 可以做数学计算
result = 1 + 2 + 3
print(result)  # 输出: 6
""",
                "key_points": ["Python是一门简洁易学的编程语言", "Python应用广泛，包括Web、AI、数据分析等", "Python代码简洁，接近自然语言"],
                "estimated_time": 10,
                "sort_order": 1
            },
            {
                "title": "变量与数据类型",
                "content": """# 变量与数据类型

## 什么是变量？

变量就像一个盒子，用来存储数据。你可以给它起一个名字，然后把数据放进去。

## Python 的基本数据类型

### 1. 整数 (int)
整数就是没有小数点的数字。

### 2. 浮点数 (float)
带小数点的数字。

### 3. 字符串 (str)
用引号包围的文字。

### 4. 布尔值 (bool)
只有两个值：True 或 False。

## 变量命名规则

- 只能包含字母、数字和下划线
- 不能以数字开头
- 不能使用 Python 关键字
- 建议使用有意义的名字
""",
                "code_example": """# 整数
age = 18
year = 2024

# 浮点数
price = 19.99
pi = 3.14159

# 字符串
name = "小明"
message = 'Hello, Python!'

# 布尔值
is_student = True
is_adult = False

# 查看变量类型
print(type(age))      # <class 'int'>
print(type(price))    # <class 'float'>
print(type(name))     # <class 'str'>
print(type(is_student))  # <class 'bool'>
""",
                "key_points": ["变量用于存储数据", "Python有四种基本数据类型：int、float、str、bool", "使用type()函数可以查看变量类型"],
                "estimated_time": 15,
                "sort_order": 2
            },
            {
                "title": "输入与输出",
                "content": """# 输入与输出

## print() - 输出函数

`print()` 函数用于在屏幕上显示信息。

## input() - 输入函数

`input()` 函数用于从用户那里获取输入。

## 格式化输出

Python 提供了多种格式化字符串的方式：
1. f-string（推荐）
2. format() 方法
3. % 格式化（旧式）
""",
                "code_example": """# 基本输出
print("Hello, World!")
print(123)
print(3.14)

# 输出多个值
name = "小明"
age = 18
print("姓名:", name, "年龄:", age)

# 获取用户输入
user_name = input("请输入你的名字: ")
print("你好,", user_name)

# f-string 格式化（推荐）
name = "小明"
age = 18
print(f"我叫{name}，今年{age}岁")

# format() 方法
print("我叫{}，今年{}岁".format(name, age))
""",
                "key_points": ["print()用于输出信息", "input()用于获取用户输入", "f-string是最推荐的格式化方式"],
                "estimated_time": 15,
                "sort_order": 3
            },
            {
                "title": "运算符",
                "content": """# 运算符

## 算术运算符

用于数学计算。

| 运算符 | 描述 | 示例 |
|--------|------|------|
| + | 加法 | 5 + 3 = 8 |
| - | 减法 | 5 - 3 = 2 |
| * | 乘法 | 5 * 3 = 15 |
| / | 除法 | 5 / 2 = 2.5 |
| // | 整除 | 5 // 2 = 2 |
| % | 取余 | 5 % 2 = 1 |
| ** | 幂运算 | 2 ** 3 = 8 |

## 比较运算符

用于比较两个值，返回布尔值。

## 逻辑运算符

用于组合条件：and、or、not
""",
                "code_example": """# 算术运算符
a = 10
b = 3

print(a + b)   # 13
print(a - b)   # 7
print(a * b)   # 30
print(a / b)   # 3.333...
print(a // b)  # 3 (整除)
print(a % b)   # 1 (取余)
print(a ** b)  # 1000 (10的3次方)

# 比较运算符
print(5 > 3)   # True
print(5 < 3)   # False
print(5 == 5)  # True
print(5 != 3)  # True
print(5 >= 5)  # True
print(5 <= 3)  # False

# 逻辑运算符
print(True and False)  # False
print(True or False)   # True
print(not True)        # False
""",
                "key_points": ["算术运算符用于数学计算", "比较运算符返回布尔值", "逻辑运算符用于组合条件"],
                "estimated_time": 15,
                "sort_order": 4
            }
        ]
        
        for lesson_data in python_beginner_lessons:
            lesson = ProgrammingLesson(course_id=python_beginner.id, **lesson_data)
            db.add(lesson)
            db.flush()
            
            # 为第一个章节添加练习题
            if lesson_data["title"] == "变量与数据类型":
                exercises = [
                    {
                        "type": "choice",
                        "title": "Python 中用什么函数查看变量类型？",
                        "description": "请选择正确答案",
                        "options": [
                            {"key": "A", "value": "typeof()"},
                            {"key": "B", "value": "type()"},
                            {"key": "C", "value": "getType()"},
                            {"key": "D", "value": "varType()"}
                        ],
                        "answer": "B",
                        "solution": "在Python中，使用 type() 函数可以查看变量的数据类型。例如：type(123) 返回 <class 'int'>",
                        "difficulty": 1,
                        "points": 10,
                        "sort_order": 1
                    },
                    {
                        "type": "choice",
                        "title": "下面哪个是正确的变量命名？",
                        "description": "请选择正确答案",
                        "options": [
                            {"key": "A", "value": "2name"},
                            {"key": "B", "value": "my-name"},
                            {"key": "C", "value": "my_name"},
                            {"key": "D", "value": "class"}
                        ],
                        "answer": "C",
                        "solution": "Python变量命名规则：只能包含字母、数字和下划线，不能以数字开头，不能使用关键字。my_name 是正确的命名方式。",
                        "difficulty": 1,
                        "points": 10,
                        "sort_order": 2
                    },
                    {
                        "type": "fill",
                        "title": "填写数据类型",
                        "description": "字符串 'Hello' 的数据类型是 ___",
                        "answer": "str",
                        "solution": "字符串（用引号包围的文本）的数据类型是 str",
                        "difficulty": 1,
                        "points": 10,
                        "sort_order": 3
                    }
                ]
                
                for ex_data in exercises:
                    exercise = ProgrammingExercise(lesson_id=lesson.id, **ex_data)
                    db.add(exercise)
        
        # Python 基础课程
        python_basic = ProgrammingCourse(
            language_id=python.id,
            title="Python 基础：流程控制",
            description="学习条件判断、循环结构，让程序具有逻辑判断能力",
            level="basic",
            level_name="基础",
            icon="📖",
            sort_order=2
        )
        db.add(python_basic)
        db.flush()
        
        python_basic_lessons = [
            {
                "title": "条件语句 if-else",
                "content": """# 条件语句

## if 语句

让程序根据条件执行不同的代码。

## 语法结构

```python
if 条件:
    # 条件为真时执行
elif 另一个条件:
    # 另一个条件为真时执行
else:
    # 所有条件都不满足时执行
```

## 注意事项

- Python 使用缩进（通常4个空格）表示代码块
- 条件后面要加冒号 `:`
""",
                "code_example": """# 简单的 if 语句
age = 18

if age >= 18:
    print("你已成年")

# if-else 语句
score = 75

if score >= 60:
    print("及格了！")
else:
    print("不及格，继续努力！")

# if-elif-else 语句
score = 85

if score >= 90:
    print("优秀！")
elif score >= 80:
    print("良好！")
elif score >= 60:
    print("及格")
else:
    print("不及格")
""",
                "key_points": ["if语句用于条件判断", "elif可以添加多个条件", "Python用缩进表示代码块"],
                "estimated_time": 20,
                "sort_order": 1
            },
            {
                "title": "for 循环",
                "content": """# for 循环

## 什么是循环？

循环让程序重复执行某段代码。

## for 循环

用于遍历序列（列表、字符串等）或指定次数的循环。

## range() 函数

生成一个数字序列，常与 for 循环配合使用。
""",
                "code_example": """# 遍历列表
fruits = ["苹果", "香蕉", "橙子"]
for fruit in fruits:
    print(fruit)

# 遍历字符串
for char in "Hello":
    print(char)

# 使用 range() 循环指定次数
for i in range(5):
    print(i)  # 输出 0, 1, 2, 3, 4

# range(start, stop, step)
for i in range(1, 10, 2):
    print(i)  # 输出 1, 3, 5, 7, 9

# 计算 1 到 100 的和
total = 0
for i in range(1, 101):
    total += i
print(f"1到100的和是: {total}")  # 5050
""",
                "key_points": ["for循环用于遍历序列", "range()生成数字序列", "range(start, stop, step)可指定范围和步长"],
                "estimated_time": 20,
                "sort_order": 2
            },
            {
                "title": "while 循环",
                "content": """# while 循环

## while 循环

当条件为真时，持续执行循环体。

## 注意事项

- 确保循环条件最终会变为 False，否则会造成无限循环
- 使用 break 可以提前退出循环
- 使用 continue 可以跳过本次循环
""",
                "code_example": """# 基本 while 循环
count = 0
while count < 5:
    print(count)
    count += 1

# 用户输入验证
password = ""
while password != "123456":
    password = input("请输入密码: ")
print("密码正确！")

# break 退出循环
while True:
    user_input = input("输入 'quit' 退出: ")
    if user_input == "quit":
        break
    print(f"你输入了: {user_input}")

# continue 跳过本次
for i in range(10):
    if i % 2 == 0:  # 跳过偶数
        continue
    print(i)  # 只输出奇数
""",
                "key_points": ["while循环在条件为真时持续执行", "break用于退出循环", "continue用于跳过本次循环"],
                "estimated_time": 20,
                "sort_order": 3
            }
        ]
        
        for lesson_data in python_basic_lessons:
            lesson = ProgrammingLesson(course_id=python_basic.id, **lesson_data)
            db.add(lesson)
        
        # ==================== C语言课程 ====================
        c_lang = lang_objects["c"]
        
        c_beginner = ProgrammingCourse(
            language_id=c_lang.id,
            title="C语言入门",
            description="学习C语言基础语法，理解计算机底层原理",
            level="beginner",
            level_name="入门",
            icon="🚀",
            sort_order=1
        )
        db.add(c_beginner)
        db.flush()
        
        c_lessons = [
            {
                "title": "认识C语言",
                "content": """# 认识 C 语言

## C语言简介

C语言是一门通用的、过程式的编程语言，由 Dennis Ritchie 在 1972 年开发。

## C语言的特点

- **高效**：接近硬件，执行速度快
- **灵活**：提供底层操作能力
- **可移植**：代码可在不同平台编译
- **基础**：许多现代语言受其影响

## C语言程序结构

每个C程序都需要一个 main 函数作为入口。
""",
                "code_example": """#include <stdio.h>

// 这是一个简单的C程序
int main() {
    printf("Hello, World!\\n");
    return 0;
}

/*
程序说明：
1. #include <stdio.h> - 包含标准输入输出库
2. int main() - 程序入口函数
3. printf() - 输出函数
4. return 0 - 表示程序正常结束
*/
""",
                "key_points": ["C语言是系统级编程语言", "main函数是程序入口", "#include用于包含头文件"],
                "estimated_time": 15,
                "sort_order": 1
            },
            {
                "title": "数据类型与变量",
                "content": """# C语言数据类型

## 基本数据类型

| 类型 | 描述 | 示例 |
|------|------|------|
| int | 整数 | 10, -5 |
| float | 单精度浮点数 | 3.14 |
| double | 双精度浮点数 | 3.14159 |
| char | 字符 | 'A', 'b' |

## 变量声明

C语言需要先声明变量类型，再使用变量。
""",
                "code_example": """#include <stdio.h>

int main() {
    // 整数类型
    int age = 18;
    int year = 2024;
    
    // 浮点数类型
    float price = 19.99;
    double pi = 3.14159265359;
    
    // 字符类型
    char grade = 'A';
    
    // 输出变量
    printf("年龄: %d\\n", age);
    printf("价格: %.2f\\n", price);
    printf("圆周率: %lf\\n", pi);
    printf("等级: %c\\n", grade);
    
    return 0;
}
""",
                "key_points": ["C语言是静态类型语言，需要声明类型", "int用于整数，float/double用于小数", "printf使用格式符输出"],
                "estimated_time": 20,
                "sort_order": 2
            }
        ]
        
        for lesson_data in c_lessons:
            lesson = ProgrammingLesson(course_id=c_beginner.id, **lesson_data)
            db.add(lesson)
        
        # ==================== Java 课程 ====================
        java = lang_objects["java"]
        
        java_beginner = ProgrammingCourse(
            language_id=java.id,
            title="Java 入门",
            description="学习Java基础语法，了解面向对象编程",
            level="beginner",
            level_name="入门",
            icon="🚀",
            sort_order=1
        )
        db.add(java_beginner)
        db.flush()
        
        java_lessons = [
            {
                "title": "认识Java",
                "content": """# 认识 Java

## Java 简介

Java 是由 Sun Microsystems 在 1995 年发布的面向对象编程语言。

## Java 的特点

- **跨平台**："一次编写，到处运行"
- **面向对象**：支持封装、继承、多态
- **安全性高**：内置安全机制
- **生态丰富**：大量框架和工具

## Java 程序结构

Java 程序由类组成，每个程序需要一个包含 main 方法的主类。
""",
                "code_example": """// 这是一个简单的 Java 程序
public class HelloWorld {
    public static void main(String[] args) {
        System.out.println("Hello, World!");
        
        // 变量声明
        int age = 18;
        String name = "小明";
        
        System.out.println("姓名: " + name);
        System.out.println("年龄: " + age);
    }
}
""",
                "key_points": ["Java是面向对象的编程语言", "Java程序由类组成", "main方法是程序入口"],
                "estimated_time": 15,
                "sort_order": 1
            }
        ]
        
        for lesson_data in java_lessons:
            lesson = ProgrammingLesson(course_id=java_beginner.id, **lesson_data)
            db.add(lesson)
        
        # ==================== C++ 课程 ====================
        cpp = lang_objects["cpp"]
        
        cpp_beginner = ProgrammingCourse(
            language_id=cpp.id,
            title="C++ 入门",
            description="学习C++基础语法，掌握面向对象编程思想",
            level="beginner",
            level_name="入门",
            icon="🚀",
            sort_order=1
        )
        db.add(cpp_beginner)
        db.flush()
        
        cpp_lessons = [
            {
                "title": "认识C++",
                "content": """# 认识 C++

## C++ 简介

C++ 是由 Bjarne Stroustrup 在 1979 年开始开发的编程语言，是 C 语言的扩展。

## C++ 的特点

- **高性能**：可进行底层操作
- **面向对象**：支持类和对象
- **兼容C语言**：可使用C语言代码
- **应用广泛**：游戏、系统软件、嵌入式等

## C++ vs C

C++ 在 C 的基础上增加了：
- 类和对象
- 模板
- 异常处理
- STL 标准库
""",
                "code_example": """#include <iostream>
using namespace std;

// 这是一个简单的 C++ 程序
int main() {
    cout << "Hello, World!" << endl;
    
    // 变量声明
    int age = 18;
    string name = "小明";
    
    cout << "姓名: " << name << endl;
    cout << "年龄: " << age << endl;
    
    return 0;
}
""",
                "key_points": ["C++是C语言的扩展，增加了面向对象特性", "使用iostream进行输入输出", "cout用于输出，cin用于输入"],
                "estimated_time": 15,
                "sort_order": 1
            }
        ]
        
        for lesson_data in cpp_lessons:
            lesson = ProgrammingLesson(course_id=cpp_beginner.id, **lesson_data)
            db.add(lesson)
        
        db.commit()
        print("✅ 编程学习数据初始化完成！")
        
        # 统计
        lang_count = db.query(ProgrammingLanguage).count()
        course_count = db.query(ProgrammingCourse).count()
        lesson_count = db.query(ProgrammingLesson).count()
        exercise_count = db.query(ProgrammingExercise).count()
        
        print(f"   - 编程语言: {lang_count} 个")
        print(f"   - 课程: {course_count} 个")
        print(f"   - 章节: {lesson_count} 个")
        print(f"   - 练习题: {exercise_count} 个")
        
    except Exception as e:
        db.rollback()
        print(f"❌ 初始化失败: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
    init_programming_data()
