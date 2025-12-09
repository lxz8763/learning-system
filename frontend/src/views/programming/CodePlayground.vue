<template>
  <div class="code-playground">
    <div class="playground-header">
      <h1>🎮 代码练习场</h1>
      <p>在这里自由编写和运行代码，探索编程的乐趣！</p>
    </div>
    
    <div class="playground-content">
      <!-- 左侧：代码编辑器 -->
      <div class="editor-section">
        <div class="section-header">
          <div class="language-select">
            <span>选择语言：</span>
            <el-select v-model="currentLanguage" @change="onLanguageChange">
              <el-option
                v-for="lang in languages"
                :key="lang.value"
                :label="lang.label"
                :value="lang.value"
              >
                <span>{{ lang.icon }} {{ lang.label }}</span>
              </el-option>
            </el-select>
          </div>
          <div class="template-select">
            <el-dropdown @command="loadTemplate">
              <el-button text>
                <el-icon><Document /></el-icon>
                代码模板
                <el-icon class="el-icon--right"><ArrowDown /></el-icon>
              </el-button>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item 
                    v-for="t in templates[currentLanguage]" 
                    :key="t.name"
                    :command="t"
                  >
                    {{ t.name }}
                  </el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </div>
        </div>
        
        <CodeEditor
          ref="editorRef"
          v-model="code"
          :language="currentLanguage"
          :show-run-button="true"
          :initial-code="defaultCode[currentLanguage]"
          @run="onCodeRun"
        />
      </div>
      
      <!-- 右侧：说明和历史 -->
      <div class="info-section">
        <el-tabs v-model="activeTab">
          <el-tab-pane label="💡 提示" name="tips">
            <div class="tips-content">
              <h4>使用说明</h4>
              <ul>
                <li>选择编程语言后，可以自由编写代码</li>
                <li>点击"运行代码"按钮执行程序</li>
                <li>支持 <strong>Python、C、C++、Java</strong> 在线运行</li>
                <li>代码执行有 5 秒超时限制</li>
              </ul>
              
              <h4>安全限制 (Python)</h4>
              <ul>
                <li>禁止文件操作（open、file）</li>
                <li>禁止网络请求</li>
                <li>禁止系统命令</li>
                <li>禁止导入危险模块</li>
              </ul>
              
              <h4>可用的Python功能</h4>
              <ul>
                <li>基本数据类型和运算</li>
                <li>控制流（if、for、while）</li>
                <li>函数定义和调用</li>
                <li>列表、字典、集合操作</li>
                <li>字符串处理</li>
                <li>数学运算（math模块）</li>
              </ul>
            </div>
          </el-tab-pane>
          
          <el-tab-pane label="📜 运行历史" name="history">
            <div class="history-content">
              <div v-if="runHistory.length === 0" class="empty-history">
                还没有运行记录
              </div>
              <div 
                v-for="(item, index) in runHistory" 
                :key="index" 
                class="history-item"
                :class="{ success: item.success, error: !item.success }"
              >
                <div class="history-header">
                  <span class="history-time">{{ item.time }}</span>
                  <span class="history-status">{{ item.success ? '✅' : '❌' }}</span>
                </div>
                <div class="history-code" @click="loadHistoryCode(item)">
                  <code>{{ truncateCode(item.code) }}</code>
                </div>
              </div>
            </div>
          </el-tab-pane>
          
          <el-tab-pane label="📚 快捷参考" name="reference">
            <div class="reference-content">
              <div v-if="currentLanguage === 'python'">
                <h4>Python 常用语法</h4>
                <pre class="ref-code">
# 变量
name = "Hello"
num = 42

# 列表
fruits = ["apple", "banana"]
fruits.append("orange")

# 字典
person = {"name": "Tom", "age": 18}

# 循环
for i in range(5):
    print(i)

# 函数
def greet(name):
    return f"Hello, {name}!"
                </pre>
              </div>
              <div v-else-if="currentLanguage === 'c'">
                <h4>C 语言常用语法</h4>
                <pre class="ref-code">
#include &lt;stdio.h&gt;

int main() {
    // 变量
    int num = 42;
    char name[] = "Hello";
    
    // 输出
    printf("Number: %d\n", num);
    
    // 循环
    for (int i = 0; i &lt; 5; i++) {
        printf("%d ", i);
    }
    
    return 0;
}
                </pre>
              </div>
              <div v-else-if="currentLanguage === 'java'">
                <h4>Java 常用语法</h4>
                <pre class="ref-code">
public class Main {
    public static void main(String[] args) {
        // 变量
        int num = 42;
        String name = "Hello";
        
        // 输出
        System.out.println(num);
        
        // 数组
        int[] arr = {1, 2, 3};
        
        // 循环
        for (int i = 0; i &lt; 5; i++) {
            System.out.println(i);
        }
    }
}
                </pre>
              </div>
            </div>
          </el-tab-pane>
        </el-tabs>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { Document, ArrowDown } from '@element-plus/icons-vue'
import CodeEditor from '@/components/CodeEditor.vue'

const editorRef = ref(null)
const currentLanguage = ref('python')
const code = ref('')
const activeTab = ref('tips')
const runHistory = ref([])

// 支持的语言
const languages = [
  { value: 'python', label: 'Python', icon: '🐍' },
  { value: 'c', label: 'C', icon: '🔷' },
  { value: 'cpp', label: 'C++', icon: '🔶' },
  { value: 'java', label: 'Java', icon: '☕' }
]

// 默认代码
const defaultCode = {
  python: `# Python 代码练习场
# 在这里编写你的代码，然后点击运行

print("Hello, World!")

# 试试这个简单的例子
name = "Python"
print(f"欢迎来到 {name} 的世界！")

# 计算 1 到 10 的和
total = sum(range(1, 11))
print(f"1到10的和是: {total}")
`,
  c: `// C 语言代码练习场
// 点击运行按钮即可编译执行

#include <stdio.h>

int main() {
    printf("Hello, World!\\n");
    
    int sum = 0;
    for (int i = 1; i <= 10; i++) {
        sum += i;
    }
    printf("1到10的和是: %d\\n", sum);
    
    return 0;
}
`,
  cpp: `// C++ 代码练习场
// 点击运行按钮即可编译执行

#include <iostream>
using namespace std;

int main() {
    cout << "Hello, World!" << endl;
    
    int sum = 0;
    for (int i = 1; i <= 10; i++) {
        sum += i;
    }
    cout << "1到10的和是: " << sum << endl;
    
    return 0;
}
`,
  java: `// Java 代码练习场
// 点击运行按钮即可编译执行

public class Main {
    public static void main(String[] args) {
        System.out.println("Hello, World!");
        
        int sum = 0;
        for (int i = 1; i <= 10; i++) {
            sum += i;
        }
        System.out.println("1到10的和是: " + sum);
    }
}
`
}

// 代码模板
const templates = {
  python: [
    {
      name: '基础输出',
      code: `# 基础输出示例
print("Hello, World!")
print("你好，世界！")
`
    },
    {
      name: '变量与运算',
      code: `# 变量与运算
a = 10
b = 3

print(f"a + b = {a + b}")
print(f"a - b = {a - b}")
print(f"a * b = {a * b}")
print(f"a / b = {a / b}")
print(f"a // b = {a // b}")
print(f"a % b = {a % b}")
print(f"a ** b = {a ** b}")
`
    },
    {
      name: '列表操作',
      code: `# 列表操作
fruits = ["苹果", "香蕉", "橙子"]

# 遍历
for fruit in fruits:
    print(fruit)

# 添加
fruits.append("葡萄")
print(f"添加后: {fruits}")

# 列表推导式
numbers = [1, 2, 3, 4, 5]
squares = [x**2 for x in numbers]
print(f"平方: {squares}")
`
    },
    {
      name: '字典操作',
      code: `# 字典操作
person = {
    "name": "小明",
    "age": 18,
    "city": "北京"
}

# 访问
print(f"姓名: {person['name']}")
print(f"年龄: {person.get('age')}")

# 遍历
for key, value in person.items():
    print(f"{key}: {value}")

# 添加
person["job"] = "学生"
print(f"更新后: {person}")
`
    },
    {
      name: '函数定义',
      code: `# 函数定义
def greet(name, greeting="你好"):
    """问候函数"""
    return f"{greeting}, {name}!"

# 调用函数
print(greet("小明"))
print(greet("小红", "早上好"))

# 带有多个参数的函数
def calculate(a, b, operation="+"):
    if operation == "+":
        return a + b
    elif operation == "-":
        return a - b
    elif operation == "*":
        return a * b
    elif operation == "/":
        return a / b if b != 0 else "除数不能为0"

print(f"10 + 5 = {calculate(10, 5)}")
print(f"10 - 5 = {calculate(10, 5, '-')}")
print(f"10 * 5 = {calculate(10, 5, '*')}")
`
    },
    {
      name: '九九乘法表',
      code: `# 九九乘法表
for i in range(1, 10):
    for j in range(1, i + 1):
        print(f"{j}×{i}={i*j}", end="\\t")
    print()
`
    },
    {
      name: '斐波那契数列',
      code: `# 斐波那契数列
def fibonacci(n):
    """生成前n个斐波那契数"""
    fib = [0, 1]
    for i in range(2, n):
        fib.append(fib[i-1] + fib[i-2])
    return fib[:n]

# 打印前20个斐波那契数
result = fibonacci(20)
print("前20个斐波那契数:")
print(result)
`
    },
    {
      name: '冒泡排序',
      code: `# 冒泡排序
def bubble_sort(arr):
    n = len(arr)
    for i in range(n):
        for j in range(0, n-i-1):
            if arr[j] > arr[j+1]:
                arr[j], arr[j+1] = arr[j+1], arr[j]
    return arr

# 测试
numbers = [64, 34, 25, 12, 22, 11, 90]
print(f"排序前: {numbers}")
sorted_numbers = bubble_sort(numbers.copy())
print(f"排序后: {sorted_numbers}")
`
    }
  ],
  c: [
    { name: 'Hello World', code: defaultCode.c }
  ],
  cpp: [
    { name: 'Hello World', code: defaultCode.cpp }
  ],
  java: [
    { name: 'Hello World', code: defaultCode.java }
  ]
}

// 切换语言
const onLanguageChange = () => {
  code.value = defaultCode[currentLanguage.value]
}

// 加载模板
const loadTemplate = (template) => {
  code.value = template.code
}

// 代码运行回调
const onCodeRun = ({ code: runCode, result }) => {
  // 添加到历史记录
  runHistory.value.unshift({
    code: runCode,
    success: result.success,
    output: result.output || result.error,
    time: new Date().toLocaleTimeString()
  })
  
  // 最多保留20条记录
  if (runHistory.value.length > 20) {
    runHistory.value.pop()
  }
}

// 从历史记录加载代码
const loadHistoryCode = (item) => {
  code.value = item.code
}

// 截断代码显示
const truncateCode = (code) => {
  const lines = code.split('\n')
  if (lines.length > 3) {
    return lines.slice(0, 3).join('\n') + '\n...'
  }
  return code
}

// 初始化
code.value = defaultCode[currentLanguage.value]
</script>

<style lang="scss" scoped>
.code-playground {
  padding: 20px;
  min-height: calc(100vh - 100px);
}

.playground-header {
  margin-bottom: 24px;
  
  h1 {
    margin: 0 0 8px 0;
    font-size: 24px;
    color: #303133;
  }
  
  p {
    margin: 0;
    color: #909399;
  }
}

.playground-content {
  display: flex;
  gap: 20px;
  
  .editor-section {
    flex: 1;
    min-width: 0;
    
    .section-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 12px;
      
      .language-select {
        display: flex;
        align-items: center;
        gap: 8px;
        
        span {
          color: #606266;
          font-size: 14px;
        }
        
        .el-select {
          width: 140px;
        }
      }
    }
  }
  
  .info-section {
    width: 320px;
    flex-shrink: 0;
    background: white;
    border-radius: 12px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
    
    :deep(.el-tabs) {
      height: 100%;
      
      .el-tabs__header {
        margin: 0;
        padding: 0 16px;
        background: #f5f7fa;
        border-radius: 12px 12px 0 0;
      }
      
      .el-tabs__content {
        padding: 16px;
        max-height: calc(100vh - 280px);
        overflow-y: auto;
      }
    }
  }
}

.tips-content, .reference-content {
  h4 {
    margin: 0 0 12px 0;
    font-size: 14px;
    color: #303133;
    
    &:not(:first-child) {
      margin-top: 20px;
    }
  }
  
  ul {
    margin: 0;
    padding-left: 20px;
    
    li {
      color: #606266;
      font-size: 13px;
      line-height: 1.8;
    }
  }
  
  .ref-code {
    background: #282c34;
    color: #abb2bf;
    padding: 12px;
    border-radius: 8px;
    font-size: 12px;
    line-height: 1.5;
    overflow-x: auto;
    white-space: pre;
  }
}

.history-content {
  .empty-history {
    text-align: center;
    color: #909399;
    padding: 40px 0;
  }
  
  .history-item {
    padding: 12px;
    border-radius: 8px;
    margin-bottom: 12px;
    cursor: pointer;
    transition: background 0.2s;
    
    &.success {
      background: #f0f9eb;
      border: 1px solid #e1f3d8;
    }
    
    &.error {
      background: #fef0f0;
      border: 1px solid #fde2e2;
    }
    
    &:hover {
      opacity: 0.9;
    }
    
    .history-header {
      display: flex;
      justify-content: space-between;
      margin-bottom: 8px;
      
      .history-time {
        font-size: 12px;
        color: #909399;
      }
    }
    
    .history-code {
      code {
        font-size: 12px;
        color: #606266;
        white-space: pre-wrap;
        word-break: break-all;
      }
    }
  }
}
</style>
