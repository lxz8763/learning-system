"""
添加更多编程课程内容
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


def add_python_advanced_courses(db):
    """添加Python进阶课程"""
    python = db.query(ProgrammingLanguage).filter(ProgrammingLanguage.slug == "python").first()
    if not python:
        print("Python语言不存在")
        return
    
    # 检查是否已有进阶课程
    existing = db.query(ProgrammingCourse).filter(
        ProgrammingCourse.language_id == python.id,
        ProgrammingCourse.level == "advanced"
    ).first()
    if existing:
        print("Python进阶课程已存在，跳过")
        return
    
    # Python 进阶课程：函数与模块
    python_functions = ProgrammingCourse(
        language_id=python.id,
        title="Python 进阶：函数与模块",
        description="深入学习函数定义、参数传递、模块导入和包管理",
        level="advanced",
        level_name="进阶",
        icon="🔧",
        sort_order=3
    )
    db.add(python_functions)
    db.flush()
    
    function_lessons = [
        {
            "title": "函数定义与调用",
            "content": """# 函数定义与调用

## 什么是函数？

函数是一段可重复使用的代码块，用于执行特定任务。

## 定义函数

使用 `def` 关键字定义函数：

```python
def 函数名(参数):
    函数体
    return 返回值
```

## 函数的好处

1. **代码复用**：避免重复编写相同的代码
2. **模块化**：将程序分解为小的、可管理的部分
3. **可读性**：使代码更易于理解和维护
""",
            "code_example": """# 定义一个简单的函数
def greet(name):
    \"\"\"向用户问好\"\"\"
    return f"你好，{name}！"

# 调用函数
message = greet("小明")
print(message)  # 输出: 你好，小明！

# 带有多个参数的函数
def add(a, b):
    return a + b

result = add(3, 5)
print(result)  # 输出: 8

# 带有默认参数的函数
def power(base, exponent=2):
    return base ** exponent

print(power(3))     # 输出: 9 (3的2次方)
print(power(3, 3))  # 输出: 27 (3的3次方)

# 无返回值的函数
def print_info(name, age):
    print(f"姓名: {name}")
    print(f"年龄: {age}")

print_info("小红", 20)
""",
            "key_points": ["使用def关键字定义函数", "函数可以有参数和返回值", "默认参数使函数调用更灵活"],
            "estimated_time": 20,
            "sort_order": 1
        },
        {
            "title": "参数类型详解",
            "content": """# 参数类型详解

## Python函数的参数类型

Python支持多种参数传递方式：

### 1. 位置参数
按顺序传递的参数。

### 2. 关键字参数
通过参数名指定的参数。

### 3. 默认参数
有默认值的参数。

### 4. 可变参数 (*args)
接收任意数量的位置参数。

### 5. 关键字可变参数 (**kwargs)
接收任意数量的关键字参数。
""",
            "code_example": """# 位置参数
def greet(name, greeting):
    print(f"{greeting}, {name}!")

greet("小明", "你好")  # 你好, 小明!

# 关键字参数
greet(greeting="早上好", name="小红")  # 早上好, 小红!

# 默认参数
def greet_with_default(name, greeting="你好"):
    print(f"{greeting}, {name}!")

greet_with_default("小明")           # 你好, 小明!
greet_with_default("小明", "晚上好")  # 晚上好, 小明!

# 可变参数 *args
def sum_all(*numbers):
    total = 0
    for num in numbers:
        total += num
    return total

print(sum_all(1, 2, 3))        # 6
print(sum_all(1, 2, 3, 4, 5))  # 15

# 关键字可变参数 **kwargs
def print_info(**info):
    for key, value in info.items():
        print(f"{key}: {value}")

print_info(name="小明", age=18, city="北京")
# 输出:
# name: 小明
# age: 18
# city: 北京

# 组合使用
def complex_func(a, b, *args, **kwargs):
    print(f"a={a}, b={b}")
    print(f"args={args}")
    print(f"kwargs={kwargs}")

complex_func(1, 2, 3, 4, x=10, y=20)
""",
            "key_points": ["*args接收任意数量的位置参数", "**kwargs接收任意数量的关键字参数", "参数顺序：位置参数 > 默认参数 > *args > **kwargs"],
            "estimated_time": 25,
            "sort_order": 2
        },
        {
            "title": "Lambda表达式",
            "content": """# Lambda表达式

## 什么是Lambda？

Lambda是一种创建小型匿名函数的方式。

## 语法

```python
lambda 参数: 表达式
```

## 使用场景

- 简单的一行函数
- 作为参数传递给其他函数
- 与 map、filter、sorted 等配合使用
""",
            "code_example": """# 普通函数 vs Lambda
def square(x):
    return x ** 2

# 等价的Lambda
square_lambda = lambda x: x ** 2

print(square(5))        # 25
print(square_lambda(5)) # 25

# Lambda用于排序
students = [
    {"name": "小明", "score": 85},
    {"name": "小红", "score": 92},
    {"name": "小刚", "score": 78}
]

# 按分数排序
sorted_students = sorted(students, key=lambda x: x["score"], reverse=True)
for s in sorted_students:
    print(f"{s['name']}: {s['score']}")

# Lambda与map配合
numbers = [1, 2, 3, 4, 5]
squared = list(map(lambda x: x ** 2, numbers))
print(squared)  # [1, 4, 9, 16, 25]

# Lambda与filter配合
even_numbers = list(filter(lambda x: x % 2 == 0, numbers))
print(even_numbers)  # [2, 4]

# 多参数Lambda
add = lambda a, b: a + b
print(add(3, 5))  # 8
""",
            "key_points": ["Lambda是匿名函数", "语法：lambda 参数: 表达式", "常与map、filter、sorted配合使用"],
            "estimated_time": 20,
            "sort_order": 3
        },
        {
            "title": "模块与包",
            "content": """# 模块与包

## 什么是模块？

模块是包含Python代码的文件（.py文件）。

## 导入模块

```python
import 模块名
from 模块名 import 函数名
from 模块名 import *
import 模块名 as 别名
```

## 什么是包？

包是包含多个模块的目录，目录中必须有 `__init__.py` 文件。

## 常用标准库

- `os`: 操作系统接口
- `sys`: 系统相关
- `math`: 数学函数
- `random`: 随机数
- `datetime`: 日期时间
- `json`: JSON处理
""",
            "code_example": """# 导入整个模块
import math
print(math.sqrt(16))  # 4.0
print(math.pi)        # 3.141592653589793

# 导入特定函数
from math import sqrt, pi
print(sqrt(25))  # 5.0
print(pi)        # 3.141592653589793

# 使用别名
import datetime as dt
now = dt.datetime.now()
print(now)

# random模块
import random
print(random.randint(1, 100))  # 1-100的随机整数
print(random.choice(['苹果', '香蕉', '橙子']))  # 随机选择

# os模块
import os
print(os.getcwd())  # 当前工作目录
print(os.listdir('.'))  # 列出当前目录文件

# json模块
import json
data = {"name": "小明", "age": 18}
json_str = json.dumps(data, ensure_ascii=False)
print(json_str)  # {"name": "小明", "age": 18}

# 解析JSON
parsed = json.loads(json_str)
print(parsed["name"])  # 小明
""",
            "key_points": ["模块是.py文件，包是包含模块的目录", "import导入整个模块，from...import导入特定内容", "掌握常用标准库：math、random、os、json等"],
            "estimated_time": 25,
            "sort_order": 4
        }
    ]
    
    for lesson_data in function_lessons:
        lesson = ProgrammingLesson(course_id=python_functions.id, **lesson_data)
        db.add(lesson)
        db.flush()
        
        # 为函数定义章节添加练习题
        if lesson_data["title"] == "函数定义与调用":
            exercises = [
                {
                    "type": "choice",
                    "title": "定义函数使用哪个关键字？",
                    "description": "请选择正确答案",
                    "options": [
                        {"key": "A", "value": "function"},
                        {"key": "B", "value": "def"},
                        {"key": "C", "value": "func"},
                        {"key": "D", "value": "define"}
                    ],
                    "answer": "B",
                    "solution": "Python使用 def 关键字来定义函数",
                    "difficulty": 1,
                    "points": 10,
                    "sort_order": 1
                },
                {
                    "type": "fill",
                    "title": "函数返回值",
                    "description": "函数使用 ___ 关键字返回值",
                    "answer": "return",
                    "solution": "Python函数使用 return 关键字返回值",
                    "difficulty": 1,
                    "points": 10,
                    "sort_order": 2
                }
            ]
            for ex in exercises:
                db.add(ProgrammingExercise(lesson_id=lesson.id, **ex))
    
    # Python 数据结构课程
    python_data_structures = ProgrammingCourse(
        language_id=python.id,
        title="Python 数据结构",
        description="掌握列表、元组、字典、集合等核心数据结构",
        level="basic",
        level_name="基础",
        icon="📊",
        sort_order=4
    )
    db.add(python_data_structures)
    db.flush()
    
    ds_lessons = [
        {
            "title": "列表(List)",
            "content": """# 列表 (List)

## 什么是列表？

列表是Python中最常用的数据结构，可以存储多个元素。

## 列表特点

- **有序**：元素按添加顺序排列
- **可变**：可以修改、添加、删除元素
- **可重复**：允许存储重复的元素
- **可嵌套**：列表中可以包含列表

## 创建列表

```python
# 使用方括号
my_list = [1, 2, 3]

# 使用list()函数
my_list = list()
```
""",
            "code_example": """# 创建列表
fruits = ["苹果", "香蕉", "橙子"]
numbers = [1, 2, 3, 4, 5]
mixed = [1, "hello", 3.14, True]

# 访问元素（索引从0开始）
print(fruits[0])   # 苹果
print(fruits[-1])  # 橙子（最后一个）

# 切片
print(numbers[1:4])   # [2, 3, 4]
print(numbers[:3])    # [1, 2, 3]
print(numbers[2:])    # [3, 4, 5]

# 修改元素
fruits[0] = "葡萄"
print(fruits)  # ['葡萄', '香蕉', '橙子']

# 添加元素
fruits.append("西瓜")      # 末尾添加
fruits.insert(1, "芒果")   # 指定位置插入
print(fruits)

# 删除元素
fruits.remove("香蕉")      # 按值删除
del fruits[0]              # 按索引删除
last = fruits.pop()        # 弹出最后一个

# 列表方法
numbers = [3, 1, 4, 1, 5, 9, 2, 6]
numbers.sort()             # 排序
print(numbers)             # [1, 1, 2, 3, 4, 5, 6, 9]
numbers.reverse()          # 反转
print(len(numbers))        # 长度: 8
print(numbers.count(1))    # 计数: 2

# 列表推导式
squares = [x**2 for x in range(1, 6)]
print(squares)  # [1, 4, 9, 16, 25]

evens = [x for x in range(10) if x % 2 == 0]
print(evens)  # [0, 2, 4, 6, 8]
""",
            "key_points": ["列表使用方括号[]创建", "索引从0开始，支持负索引", "常用方法：append、insert、remove、pop、sort"],
            "estimated_time": 25,
            "sort_order": 1
        },
        {
            "title": "字典(Dict)",
            "content": """# 字典 (Dictionary)

## 什么是字典？

字典是键值对的集合，通过键来访问值。

## 字典特点

- **键值对**：每个元素由键(key)和值(value)组成
- **键唯一**：键不能重复
- **可变**：可以添加、修改、删除
- **无序**：Python 3.7+ 保持插入顺序

## 创建字典

```python
# 使用花括号
my_dict = {"key": "value"}

# 使用dict()函数
my_dict = dict(name="小明", age=18)
```
""",
            "code_example": """# 创建字典
person = {
    "name": "小明",
    "age": 18,
    "city": "北京"
}

# 访问值
print(person["name"])      # 小明
print(person.get("age"))   # 18
print(person.get("job", "未知"))  # 未知（默认值）

# 修改值
person["age"] = 19
print(person)

# 添加新键值对
person["job"] = "学生"
print(person)

# 删除
del person["city"]
job = person.pop("job")  # 删除并返回值

# 遍历字典
for key in person:
    print(f"{key}: {person[key]}")

# 遍历键值对
for key, value in person.items():
    print(f"{key}: {value}")

# 获取所有键和值
print(person.keys())    # dict_keys(['name', 'age'])
print(person.values())  # dict_values(['小明', 19])

# 检查键是否存在
if "name" in person:
    print("name存在")

# 字典推导式
squares = {x: x**2 for x in range(1, 6)}
print(squares)  # {1: 1, 2: 4, 3: 9, 4: 16, 5: 25}

# 嵌套字典
students = {
    "s001": {"name": "小明", "score": 85},
    "s002": {"name": "小红", "score": 92}
}
print(students["s001"]["name"])  # 小明
""",
            "key_points": ["字典使用花括号{}创建，键值对用冒号分隔", "使用get()方法可以设置默认值", "items()返回键值对，keys()返回键，values()返回值"],
            "estimated_time": 25,
            "sort_order": 2
        },
        {
            "title": "元组与集合",
            "content": """# 元组与集合

## 元组 (Tuple)

元组是**不可变**的有序序列。

```python
my_tuple = (1, 2, 3)
```

## 集合 (Set)

集合是**无序**的、**不重复**的元素集。

```python
my_set = {1, 2, 3}
```

## 何时使用？

- **元组**：数据不需要修改时（如坐标、RGB颜色）
- **集合**：需要去重或进行集合运算时
""",
            "code_example": """# ========== 元组 ==========
# 创建元组
point = (3, 4)
rgb = (255, 128, 0)
single = (1,)  # 单元素元组需要逗号

# 访问元素
print(point[0])  # 3
print(point[1])  # 4

# 元组解包
x, y = point
print(f"x={x}, y={y}")

# 元组不可修改
# point[0] = 5  # 错误！TypeError

# 元组方法
numbers = (1, 2, 3, 2, 4, 2)
print(numbers.count(2))  # 3
print(numbers.index(3))  # 2

# ========== 集合 ==========
# 创建集合
fruits = {"苹果", "香蕉", "橙子"}
numbers = set([1, 2, 2, 3, 3, 3])  # 自动去重
print(numbers)  # {1, 2, 3}

# 添加和删除
fruits.add("葡萄")
fruits.remove("香蕉")  # 不存在会报错
fruits.discard("西瓜")  # 不存在不报错

# 集合运算
a = {1, 2, 3, 4}
b = {3, 4, 5, 6}

print(a | b)  # 并集: {1, 2, 3, 4, 5, 6}
print(a & b)  # 交集: {3, 4}
print(a - b)  # 差集: {1, 2}
print(a ^ b)  # 对称差集: {1, 2, 5, 6}

# 集合推导式
squares = {x**2 for x in range(1, 6)}
print(squares)  # {1, 4, 9, 16, 25}

# 去重应用
names = ["小明", "小红", "小明", "小刚", "小红"]
unique_names = list(set(names))
print(unique_names)  # ['小红', '小刚', '小明']
""",
            "key_points": ["元组不可变，用圆括号创建", "集合无序且元素唯一，用花括号创建", "集合支持并集、交集、差集等运算"],
            "estimated_time": 25,
            "sort_order": 3
        }
    ]
    
    for lesson_data in ds_lessons:
        lesson = ProgrammingLesson(course_id=python_data_structures.id, **lesson_data)
        db.add(lesson)
        db.flush()
        
        if lesson_data["title"] == "列表(List)":
            exercises = [
                {
                    "type": "choice",
                    "title": "在列表末尾添加元素使用哪个方法？",
                    "options": [
                        {"key": "A", "value": "add()"},
                        {"key": "B", "value": "append()"},
                        {"key": "C", "value": "insert()"},
                        {"key": "D", "value": "push()"}
                    ],
                    "answer": "B",
                    "solution": "append()方法在列表末尾添加元素，insert()在指定位置插入",
                    "difficulty": 1,
                    "points": 10,
                    "sort_order": 1
                },
                {
                    "type": "choice",
                    "title": "获取列表最后一个元素的索引是？",
                    "options": [
                        {"key": "A", "value": "0"},
                        {"key": "B", "value": "1"},
                        {"key": "C", "value": "-1"},
                        {"key": "D", "value": "last"}
                    ],
                    "answer": "C",
                    "solution": "Python支持负索引，-1表示最后一个元素",
                    "difficulty": 1,
                    "points": 10,
                    "sort_order": 2
                }
            ]
            for ex in exercises:
                db.add(ProgrammingExercise(lesson_id=lesson.id, **ex))
    
    print("✅ Python进阶课程添加完成")


def add_c_more_courses(db):
    """添加更多C语言课程"""
    c_lang = db.query(ProgrammingLanguage).filter(ProgrammingLanguage.slug == "c").first()
    if not c_lang:
        print("C语言不存在")
        return
    
    # 检查基础课程章节数
    beginner_course = db.query(ProgrammingCourse).filter(
        ProgrammingCourse.language_id == c_lang.id,
        ProgrammingCourse.level == "beginner"
    ).first()
    
    if beginner_course:
        lesson_count = db.query(ProgrammingLesson).filter(
            ProgrammingLesson.course_id == beginner_course.id
        ).count()
        
        if lesson_count >= 5:
            print("C语言入门课程已有足够章节，跳过")
        else:
            # 添加更多入门章节
            new_lessons = [
                {
                    "title": "运算符与表达式",
                    "content": """# 运算符与表达式

## 算术运算符

| 运算符 | 描述 | 示例 |
|--------|------|------|
| + | 加法 | a + b |
| - | 减法 | a - b |
| * | 乘法 | a * b |
| / | 除法 | a / b |
| % | 取余 | a % b |
| ++ | 自增 | a++ |
| -- | 自减 | a-- |

## 关系运算符

用于比较两个值，返回0（假）或1（真）。

## 逻辑运算符

- `&&` 逻辑与
- `||` 逻辑或
- `!` 逻辑非
""",
                    "code_example": """#include <stdio.h>

int main() {
    // 算术运算
    int a = 10, b = 3;
    printf("a + b = %d\\n", a + b);   // 13
    printf("a - b = %d\\n", a - b);   // 7
    printf("a * b = %d\\n", a * b);   // 30
    printf("a / b = %d\\n", a / b);   // 3 (整数除法)
    printf("a %% b = %d\\n", a % b);  // 1 (取余)
    
    // 自增自减
    int c = 5;
    printf("c++ = %d\\n", c++);  // 5 (先用后加)
    printf("c = %d\\n", c);      // 6
    printf("++c = %d\\n", ++c);  // 7 (先加后用)
    
    // 关系运算
    printf("a > b: %d\\n", a > b);   // 1 (真)
    printf("a == b: %d\\n", a == b); // 0 (假)
    
    // 逻辑运算
    int x = 1, y = 0;
    printf("x && y: %d\\n", x && y); // 0
    printf("x || y: %d\\n", x || y); // 1
    printf("!x: %d\\n", !x);         // 0
    
    return 0;
}
""",
                    "key_points": ["C语言整数除法会截断小数部分", "++a先加后用，a++先用后加", "逻辑运算中0为假，非0为真"],
                    "estimated_time": 20,
                    "sort_order": 3
                },
                {
                    "title": "条件语句",
                    "content": """# 条件语句

## if 语句

```c
if (条件) {
    // 条件为真时执行
}
```

## if-else 语句

```c
if (条件) {
    // 条件为真
} else {
    // 条件为假
}
```

## switch 语句

用于多分支选择。
""",
                    "code_example": """#include <stdio.h>

int main() {
    // if-else
    int score = 85;
    
    if (score >= 90) {
        printf("优秀\\n");
    } else if (score >= 80) {
        printf("良好\\n");
    } else if (score >= 60) {
        printf("及格\\n");
    } else {
        printf("不及格\\n");
    }
    
    // switch语句
    int day = 3;
    switch (day) {
        case 1:
            printf("星期一\\n");
            break;
        case 2:
            printf("星期二\\n");
            break;
        case 3:
            printf("星期三\\n");
            break;
        default:
            printf("其他\\n");
    }
    
    // 三元运算符
    int a = 10, b = 20;
    int max = (a > b) ? a : b;
    printf("较大值: %d\\n", max);
    
    return 0;
}
""",
                    "key_points": ["if语句条件用圆括号包围", "switch的case后需要break", "三元运算符：条件 ? 真值 : 假值"],
                    "estimated_time": 20,
                    "sort_order": 4
                },
                {
                    "title": "循环语句",
                    "content": """# 循环语句

## for 循环

```c
for (初始化; 条件; 更新) {
    循环体
}
```

## while 循环

```c
while (条件) {
    循环体
}
```

## do-while 循环

```c
do {
    循环体
} while (条件);
```

先执行一次，再判断条件。
""",
                    "code_example": """#include <stdio.h>

int main() {
    // for循环
    printf("for循环:\\n");
    for (int i = 1; i <= 5; i++) {
        printf("%d ", i);
    }
    printf("\\n");
    
    // while循环
    printf("while循环:\\n");
    int j = 1;
    while (j <= 5) {
        printf("%d ", j);
        j++;
    }
    printf("\\n");
    
    // do-while循环
    printf("do-while循环:\\n");
    int k = 1;
    do {
        printf("%d ", k);
        k++;
    } while (k <= 5);
    printf("\\n");
    
    // 嵌套循环 - 打印九九乘法表
    printf("九九乘法表:\\n");
    for (int i = 1; i <= 9; i++) {
        for (int j = 1; j <= i; j++) {
            printf("%d*%d=%d\\t", j, i, i*j);
        }
        printf("\\n");
    }
    
    // break和continue
    for (int i = 1; i <= 10; i++) {
        if (i == 5) continue;  // 跳过5
        if (i == 8) break;     // 遇到8停止
        printf("%d ", i);
    }
    printf("\\n");
    
    return 0;
}
""",
                    "key_points": ["for循环适合已知次数的循环", "while循环适合条件控制的循环", "do-while至少执行一次"],
                    "estimated_time": 25,
                    "sort_order": 5
                }
            ]
            
            for lesson_data in new_lessons:
                existing = db.query(ProgrammingLesson).filter(
                    ProgrammingLesson.course_id == beginner_course.id,
                    ProgrammingLesson.title == lesson_data["title"]
                ).first()
                if not existing:
                    lesson = ProgrammingLesson(course_id=beginner_course.id, **lesson_data)
                    db.add(lesson)
    
    # 添加C语言基础课程：数组与指针
    existing_course = db.query(ProgrammingCourse).filter(
        ProgrammingCourse.language_id == c_lang.id,
        ProgrammingCourse.title.contains("数组")
    ).first()
    
    if not existing_course:
        c_arrays = ProgrammingCourse(
            language_id=c_lang.id,
            title="C语言基础：数组与指针",
            description="掌握数组的使用和指针的概念",
            level="basic",
            level_name="基础",
            icon="📖",
            sort_order=2
        )
        db.add(c_arrays)
        db.flush()
        
        array_lessons = [
            {
                "title": "一维数组",
                "content": """# 一维数组

## 什么是数组？

数组是存储相同类型元素的连续内存空间。

## 声明数组

```c
数据类型 数组名[大小];
```

## 初始化数组

```c
int arr[5] = {1, 2, 3, 4, 5};
int arr[] = {1, 2, 3};  // 自动计算大小
```
""",
                "code_example": """#include <stdio.h>

int main() {
    // 声明和初始化
    int numbers[5] = {10, 20, 30, 40, 50};
    
    // 访问元素
    printf("第一个元素: %d\\n", numbers[0]);
    printf("第三个元素: %d\\n", numbers[2]);
    
    // 修改元素
    numbers[1] = 25;
    
    // 遍历数组
    printf("数组元素: ");
    for (int i = 0; i < 5; i++) {
        printf("%d ", numbers[i]);
    }
    printf("\\n");
    
    // 计算数组长度
    int length = sizeof(numbers) / sizeof(numbers[0]);
    printf("数组长度: %d\\n", length);
    
    // 数组求和
    int sum = 0;
    for (int i = 0; i < 5; i++) {
        sum += numbers[i];
    }
    printf("数组和: %d\\n", sum);
    
    // 找最大值
    int max = numbers[0];
    for (int i = 1; i < 5; i++) {
        if (numbers[i] > max) {
            max = numbers[i];
        }
    }
    printf("最大值: %d\\n", max);
    
    return 0;
}
""",
                "key_points": ["数组索引从0开始", "数组大小在声明时确定", "sizeof可以计算数组大小"],
                "estimated_time": 25,
                "sort_order": 1
            },
            {
                "title": "指针基础",
                "content": """# 指针基础

## 什么是指针？

指针是存储内存地址的变量。

## 指针运算符

- `&` 取地址运算符
- `*` 解引用运算符

## 声明指针

```c
数据类型 *指针名;
```
""",
                "code_example": """#include <stdio.h>

int main() {
    int num = 10;
    int *ptr = &num;  // ptr指向num的地址
    
    printf("num的值: %d\\n", num);
    printf("num的地址: %p\\n", &num);
    printf("ptr的值(地址): %p\\n", ptr);
    printf("ptr指向的值: %d\\n", *ptr);
    
    // 通过指针修改值
    *ptr = 20;
    printf("修改后num的值: %d\\n", num);
    
    // 指针与数组
    int arr[] = {1, 2, 3, 4, 5};
    int *p = arr;  // 数组名就是首元素地址
    
    printf("\\n数组元素:\\n");
    for (int i = 0; i < 5; i++) {
        printf("arr[%d] = %d, *(p+%d) = %d\\n", 
               i, arr[i], i, *(p + i));
    }
    
    // 指针算术
    printf("\\n指针算术:\\n");
    printf("p = %p\\n", p);
    printf("p+1 = %p\\n", p + 1);
    printf("p+2 = %p\\n", p + 2);
    
    return 0;
}
""",
                "key_points": ["&取地址，*解引用", "数组名是首元素地址", "指针加1移动一个元素大小"],
                "estimated_time": 30,
                "sort_order": 2
            }
        ]
        
        for lesson_data in array_lessons:
            lesson = ProgrammingLesson(course_id=c_arrays.id, **lesson_data)
            db.add(lesson)
    
    print("✅ C语言课程添加完成")


def add_java_more_courses(db):
    """添加更多Java课程"""
    java = db.query(ProgrammingLanguage).filter(ProgrammingLanguage.slug == "java").first()
    if not java:
        print("Java语言不存在")
        return
    
    # 检查入门课程章节数
    beginner_course = db.query(ProgrammingCourse).filter(
        ProgrammingCourse.language_id == java.id,
        ProgrammingCourse.level == "beginner"
    ).first()
    
    if beginner_course:
        lesson_count = db.query(ProgrammingLesson).filter(
            ProgrammingLesson.course_id == beginner_course.id
        ).count()
        
        if lesson_count < 4:
            new_lessons = [
                {
                    "title": "变量与数据类型",
                    "content": """# Java 变量与数据类型

## 基本数据类型

| 类型 | 大小 | 范围 |
|------|------|------|
| byte | 1字节 | -128 ~ 127 |
| short | 2字节 | -32768 ~ 32767 |
| int | 4字节 | 约±21亿 |
| long | 8字节 | 很大 |
| float | 4字节 | 单精度小数 |
| double | 8字节 | 双精度小数 |
| char | 2字节 | 单个字符 |
| boolean | 1位 | true/false |

## 引用类型

- String
- 数组
- 类和对象
""",
                    "code_example": """public class DataTypes {
    public static void main(String[] args) {
        // 整数类型
        byte b = 100;
        short s = 10000;
        int i = 100000;
        long l = 10000000000L;  // 注意L后缀
        
        // 浮点类型
        float f = 3.14f;  // 注意f后缀
        double d = 3.14159265359;
        
        // 字符类型
        char c = 'A';
        
        // 布尔类型
        boolean flag = true;
        
        // 字符串（引用类型）
        String name = "小明";
        
        // 输出
        System.out.println("byte: " + b);
        System.out.println("int: " + i);
        System.out.println("double: " + d);
        System.out.println("char: " + c);
        System.out.println("boolean: " + flag);
        System.out.println("String: " + name);
        
        // 类型转换
        int num = 100;
        double doubleNum = num;  // 自动转换
        System.out.println("自动转换: " + doubleNum);
        
        double pi = 3.14;
        int intPi = (int) pi;  // 强制转换
        System.out.println("强制转换: " + intPi);
    }
}
""",
                    "key_points": ["Java是强类型语言，变量必须声明类型", "long用L后缀，float用f后缀", "小类型可自动转大类型，反之需强制转换"],
                    "estimated_time": 20,
                    "sort_order": 2
                },
                {
                    "title": "运算符与控制流",
                    "content": """# 运算符与控制流

## 运算符

Java支持算术、关系、逻辑、赋值等运算符。

## 控制流语句

- if-else
- switch
- for
- while
- do-while
""",
                    "code_example": """public class ControlFlow {
    public static void main(String[] args) {
        // if-else
        int score = 85;
        if (score >= 90) {
            System.out.println("优秀");
        } else if (score >= 80) {
            System.out.println("良好");
        } else if (score >= 60) {
            System.out.println("及格");
        } else {
            System.out.println("不及格");
        }
        
        // switch (Java 12+)
        int day = 3;
        String dayName = switch (day) {
            case 1 -> "星期一";
            case 2 -> "星期二";
            case 3 -> "星期三";
            default -> "其他";
        };
        System.out.println(dayName);
        
        // for循环
        System.out.println("for循环:");
        for (int i = 1; i <= 5; i++) {
            System.out.print(i + " ");
        }
        System.out.println();
        
        // 增强for循环
        int[] numbers = {1, 2, 3, 4, 5};
        System.out.println("增强for循环:");
        for (int num : numbers) {
            System.out.print(num + " ");
        }
        System.out.println();
        
        // while循环
        int j = 1;
        while (j <= 3) {
            System.out.println("while: " + j);
            j++;
        }
    }
}
""",
                    "key_points": ["Java的switch支持字符串和枚举", "增强for循环用于遍历数组和集合", "break跳出循环，continue跳过本次"],
                    "estimated_time": 25,
                    "sort_order": 3
                },
                {
                    "title": "面向对象基础",
                    "content": """# 面向对象基础

## 类与对象

- **类**：对象的模板/蓝图
- **对象**：类的实例

## 类的组成

- 属性（成员变量）
- 方法（成员函数）
- 构造方法

## 封装

使用private保护数据，通过getter/setter访问。
""",
                    "code_example": """// 定义类
class Student {
    // 属性
    private String name;
    private int age;
    
    // 构造方法
    public Student(String name, int age) {
        this.name = name;
        this.age = age;
    }
    
    // getter和setter
    public String getName() {
        return name;
    }
    
    public void setName(String name) {
        this.name = name;
    }
    
    public int getAge() {
        return age;
    }
    
    public void setAge(int age) {
        if (age > 0) {
            this.age = age;
        }
    }
    
    // 方法
    public void study() {
        System.out.println(name + "正在学习...");
    }
    
    public void introduce() {
        System.out.println("我叫" + name + "，今年" + age + "岁");
    }
}

// 使用类
public class OOPBasics {
    public static void main(String[] args) {
        // 创建对象
        Student s1 = new Student("小明", 18);
        Student s2 = new Student("小红", 17);
        
        // 调用方法
        s1.introduce();
        s1.study();
        
        s2.introduce();
        
        // 使用setter修改属性
        s1.setAge(19);
        System.out.println(s1.getName() + "现在" + s1.getAge() + "岁");
    }
}
""",
                    "key_points": ["类是对象的模板，对象是类的实例", "使用private封装属性", "通过构造方法初始化对象"],
                    "estimated_time": 30,
                    "sort_order": 4
                }
            ]
            
            for lesson_data in new_lessons:
                existing = db.query(ProgrammingLesson).filter(
                    ProgrammingLesson.course_id == beginner_course.id,
                    ProgrammingLesson.title == lesson_data["title"]
                ).first()
                if not existing:
                    lesson = ProgrammingLesson(course_id=beginner_course.id, **lesson_data)
                    db.add(lesson)
    
    print("✅ Java课程添加完成")


def add_cpp_more_courses(db):
    """添加更多C++课程"""
    cpp = db.query(ProgrammingLanguage).filter(ProgrammingLanguage.slug == "cpp").first()
    if not cpp:
        print("C++语言不存在")
        return
    
    beginner_course = db.query(ProgrammingCourse).filter(
        ProgrammingCourse.language_id == cpp.id,
        ProgrammingCourse.level == "beginner"
    ).first()
    
    if beginner_course:
        lesson_count = db.query(ProgrammingLesson).filter(
            ProgrammingLesson.course_id == beginner_course.id
        ).count()
        
        if lesson_count < 4:
            new_lessons = [
                {
                    "title": "变量与数据类型",
                    "content": """# C++ 变量与数据类型

## 基本数据类型

C++继承了C的数据类型，并增加了bool类型。

| 类型 | 描述 |
|------|------|
| int | 整数 |
| float | 单精度浮点 |
| double | 双精度浮点 |
| char | 字符 |
| bool | 布尔值 |
| string | 字符串(需要头文件) |

## 变量声明

```cpp
类型 变量名 = 初始值;
```
""",
                    "code_example": """#include <iostream>
#include <string>
using namespace std;

int main() {
    // 基本数据类型
    int age = 18;
    float score = 85.5f;
    double pi = 3.14159265359;
    char grade = 'A';
    bool isStudent = true;
    
    // string需要包含<string>头文件
    string name = "小明";
    
    // 输出
    cout << "姓名: " << name << endl;
    cout << "年龄: " << age << endl;
    cout << "分数: " << score << endl;
    cout << "等级: " << grade << endl;
    cout << "是否学生: " << boolalpha << isStudent << endl;
    
    // 常量
    const double PI = 3.14159;
    cout << "圆周率: " << PI << endl;
    
    // 类型推断 (C++11)
    auto x = 10;        // int
    auto y = 3.14;      // double
    auto s = "hello";   // const char*
    
    // 输入
    int num;
    cout << "请输入一个数字: ";
    cin >> num;
    cout << "你输入了: " << num << endl;
    
    return 0;
}
""",
                    "key_points": ["C++使用cout输出，cin输入", "string是C++的字符串类", "auto可以自动推断类型(C++11)"],
                    "estimated_time": 20,
                    "sort_order": 2
                },
                {
                    "title": "函数",
                    "content": """# C++ 函数

## 函数定义

```cpp
返回类型 函数名(参数列表) {
    函数体
    return 返回值;
}
```

## 函数重载

C++允许同名函数有不同参数列表。

## 默认参数

可以为参数指定默认值。

## 引用参数

使用&可以传递引用，修改原变量。
""",
                    "code_example": """#include <iostream>
using namespace std;

// 基本函数
int add(int a, int b) {
    return a + b;
}

// 函数重载
double add(double a, double b) {
    return a + b;
}

int add(int a, int b, int c) {
    return a + b + c;
}

// 默认参数
void greet(string name = "朋友") {
    cout << "你好, " << name << "!" << endl;
}

// 引用参数（可修改原值）
void swap(int &a, int &b) {
    int temp = a;
    a = b;
    b = temp;
}

// 指针参数
void increment(int *p) {
    (*p)++;
}

int main() {
    // 调用重载函数
    cout << add(3, 5) << endl;       // 8
    cout << add(3.14, 2.86) << endl; // 6.0
    cout << add(1, 2, 3) << endl;    // 6
    
    // 默认参数
    greet();         // 你好, 朋友!
    greet("小明");   // 你好, 小明!
    
    // 引用参数
    int x = 10, y = 20;
    cout << "交换前: x=" << x << ", y=" << y << endl;
    swap(x, y);
    cout << "交换后: x=" << x << ", y=" << y << endl;
    
    // 指针参数
    int num = 5;
    increment(&num);
    cout << "递增后: " << num << endl;  // 6
    
    return 0;
}
""",
                    "key_points": ["C++支持函数重载（同名不同参数）", "引用参数使用&，可修改原值", "默认参数从右向左设置"],
                    "estimated_time": 25,
                    "sort_order": 3
                },
                {
                    "title": "类与对象",
                    "content": """# C++ 类与对象

## 类的定义

```cpp
class 类名 {
public:
    // 公有成员
private:
    // 私有成员
};
```

## 构造函数与析构函数

- 构造函数：创建对象时调用
- 析构函数：销毁对象时调用
""",
                    "code_example": """#include <iostream>
#include <string>
using namespace std;

class Student {
private:
    string name;
    int age;
    
public:
    // 构造函数
    Student(string n, int a) : name(n), age(a) {
        cout << name << " 对象被创建" << endl;
    }
    
    // 析构函数
    ~Student() {
        cout << name << " 对象被销毁" << endl;
    }
    
    // getter
    string getName() const { return name; }
    int getAge() const { return age; }
    
    // setter
    void setAge(int a) {
        if (a > 0) age = a;
    }
    
    // 成员函数
    void introduce() {
        cout << "我叫" << name << "，今年" << age << "岁" << endl;
    }
    
    void study() {
        cout << name << "正在学习..." << endl;
    }
};

int main() {
    // 栈上创建对象
    Student s1("小明", 18);
    s1.introduce();
    s1.study();
    
    // 修改年龄
    s1.setAge(19);
    cout << s1.getName() << "现在" << s1.getAge() << "岁" << endl;
    
    // 堆上创建对象
    Student *s2 = new Student("小红", 17);
    s2->introduce();
    delete s2;  // 手动释放内存
    
    return 0;
}  // s1在这里自动销毁
""",
                    "key_points": ["public公有，private私有", "构造函数用于初始化，析构函数用于清理", "堆对象用new创建，delete释放"],
                    "estimated_time": 30,
                    "sort_order": 4
                }
            ]
            
            for lesson_data in new_lessons:
                existing = db.query(ProgrammingLesson).filter(
                    ProgrammingLesson.course_id == beginner_course.id,
                    ProgrammingLesson.title == lesson_data["title"]
                ).first()
                if not existing:
                    lesson = ProgrammingLesson(course_id=beginner_course.id, **lesson_data)
                    db.add(lesson)
    
    print("✅ C++课程添加完成")


def main():
    db = SessionLocal()
    try:
        print("开始添加更多课程内容...\n")
        
        add_python_advanced_courses(db)
        add_c_more_courses(db)
        add_java_more_courses(db)
        add_cpp_more_courses(db)
        
        db.commit()
        
        # 统计
        print("\n📊 课程统计:")
        languages = db.query(ProgrammingLanguage).all()
        for lang in languages:
            course_count = db.query(ProgrammingCourse).filter(
                ProgrammingCourse.language_id == lang.id
            ).count()
            lesson_count = db.query(ProgrammingLesson).join(ProgrammingCourse).filter(
                ProgrammingCourse.language_id == lang.id
            ).count()
            print(f"  {lang.icon} {lang.name}: {course_count}个课程, {lesson_count}个章节")
        
        total_exercises = db.query(ProgrammingExercise).count()
        print(f"\n  📝 总练习题数: {total_exercises}")
        
    except Exception as e:
        db.rollback()
        print(f"❌ 添加失败: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
