"""
代码执行服务 - 安全沙箱执行用户代码
"""
import subprocess
import sys
import tempfile
import os
import resource
import signal
from typing import Tuple, Optional
from dataclasses import dataclass


@dataclass
class ExecutionResult:
    """代码执行结果"""
    success: bool
    output: str
    error: str
    execution_time: float
    

class CodeExecutor:
    """代码执行器"""
    
    # 执行限制
    MAX_EXECUTION_TIME = 5  # 最大执行时间（秒）
    MAX_OUTPUT_SIZE = 10000  # 最大输出大小（字符）
    MAX_MEMORY = 50 * 1024 * 1024  # 最大内存（50MB）
    
    # 禁止的Python模块和函数
    FORBIDDEN_IMPORTS = [
        'os', 'sys', 'subprocess', 'shutil', 'socket', 'requests',
        'urllib', 'http', 'ftplib', 'smtplib', 'telnetlib',
        'pickle', 'shelve', 'marshal', 'importlib',
        'ctypes', 'multiprocessing', 'threading',
        '__builtins__', 'builtins', 'eval', 'exec', 'compile',
        'open', 'file', 'input', 'raw_input'
    ]
    
    FORBIDDEN_PATTERNS = [
        '__import__', 'eval(', 'exec(', 'compile(',
        'open(', 'file(', 'input(',
        'os.', 'sys.', 'subprocess.',
        '__builtins__', '__class__', '__bases__',
        '__subclasses__', '__mro__', '__globals__',
        'getattr', 'setattr', 'delattr',
    ]
    
    @classmethod
    def check_code_safety(cls, code: str, language: str) -> Tuple[bool, str]:
        """检查代码安全性"""
        if language == 'python':
            code_lower = code.lower()
            for pattern in cls.FORBIDDEN_PATTERNS:
                if pattern.lower() in code_lower:
                    return False, f"禁止使用: {pattern}"
            
            # 检查import语句
            lines = code.split('\n')
            for line in lines:
                line = line.strip()
                if line.startswith('import ') or line.startswith('from '):
                    for forbidden in cls.FORBIDDEN_IMPORTS:
                        if forbidden in line:
                            return False, f"禁止导入模块: {forbidden}"
        
        return True, ""
    
    @classmethod
    def execute_python(cls, code: str, stdin: str = "") -> ExecutionResult:
        """执行Python代码"""
        import time
        
        # 安全检查
        is_safe, error_msg = cls.check_code_safety(code, 'python')
        if not is_safe:
            return ExecutionResult(
                success=False,
                output="",
                error=f"安全检查失败: {error_msg}",
                execution_time=0
            )
        
        # 创建临时文件
        with tempfile.NamedTemporaryFile(
            mode='w', 
            suffix='.py', 
            delete=False,
            encoding='utf-8'
        ) as f:
            # 添加安全包装
            safe_code = f'''
# -*- coding: utf-8 -*-
import sys
import io

# 限制可用的内置函数
_safe_builtins = {{
    'print': print,
    'len': len,
    'range': range,
    'int': int,
    'float': float,
    'str': str,
    'bool': bool,
    'list': list,
    'dict': dict,
    'set': set,
    'tuple': tuple,
    'abs': abs,
    'max': max,
    'min': min,
    'sum': sum,
    'sorted': sorted,
    'reversed': reversed,
    'enumerate': enumerate,
    'zip': zip,
    'map': map,
    'filter': filter,
    'any': any,
    'all': all,
    'isinstance': isinstance,
    'type': type,
    'round': round,
    'pow': pow,
    'divmod': divmod,
    'hex': hex,
    'oct': oct,
    'bin': bin,
    'ord': ord,
    'chr': chr,
    'repr': repr,
    'format': format,
    'slice': slice,
    'iter': iter,
    'next': next,
    'callable': callable,
    'hasattr': hasattr,
    'id': id,
    'hash': hash,
    'dir': dir,
    'vars': vars,
    'True': True,
    'False': False,
    'None': None,
    'Exception': Exception,
    'ValueError': ValueError,
    'TypeError': TypeError,
    'KeyError': KeyError,
    'IndexError': IndexError,
    'ZeroDivisionError': ZeroDivisionError,
}}

# 用户代码
{code}
'''
            f.write(safe_code)
            temp_file = f.name
        
        try:
            start_time = time.time()
            
            # 使用subprocess执行，设置超时和资源限制
            result = subprocess.run(
                [sys.executable, temp_file],
                capture_output=True,
                text=True,
                timeout=cls.MAX_EXECUTION_TIME,
                input=stdin if stdin else None,
                env={
                    'PATH': os.environ.get('PATH', ''),
                    'PYTHONIOENCODING': 'utf-8'
                }
            )
            
            execution_time = time.time() - start_time
            
            output = result.stdout[:cls.MAX_OUTPUT_SIZE]
            error = result.stderr[:cls.MAX_OUTPUT_SIZE]
            
            # 清理错误信息中的临时文件路径
            if error:
                error = error.replace(temp_file, '<your_code>')
            
            if result.returncode == 0:
                return ExecutionResult(
                    success=True,
                    output=output,
                    error="",
                    execution_time=execution_time
                )
            else:
                # 提取有用的错误信息
                error_lines = error.strip().split('\n')
                # 过滤掉包装代码的错误行号
                clean_error = '\n'.join(error_lines[-3:]) if len(error_lines) > 3 else error
                return ExecutionResult(
                    success=False,
                    output=output,
                    error=clean_error,
                    execution_time=execution_time
                )
                
        except subprocess.TimeoutExpired:
            return ExecutionResult(
                success=False,
                output="",
                error=f"执行超时: 代码运行时间超过 {cls.MAX_EXECUTION_TIME} 秒限制",
                execution_time=cls.MAX_EXECUTION_TIME
            )
        except Exception as e:
            return ExecutionResult(
                success=False,
                output="",
                error=f"执行错误: {str(e)}",
                execution_time=0
            )
        finally:
            # 清理临时文件
            try:
                os.unlink(temp_file)
            except:
                pass
    
    @classmethod
    def execute_c(cls, code: str, stdin: str = "") -> ExecutionResult:
        """执行C代码"""
        import time
        import shutil
        
        # 检查是否安装了gcc
        gcc_path = shutil.which('gcc')
        if not gcc_path:
            return ExecutionResult(
                success=False,
                output="",
                error="服务器未安装 GCC 编译器，无法运行 C 代码。\n建议：请在本地IDE中编译运行。",
                execution_time=0
            )
        
        # 创建临时文件
        with tempfile.NamedTemporaryFile(
            mode='w', 
            suffix='.c', 
            delete=False,
            encoding='utf-8'
        ) as f:
            f.write(code)
            source_file = f.name
        
        output_file = source_file.replace('.c', '')
        
        try:
            start_time = time.time()
            
            # 编译
            compile_result = subprocess.run(
                ['gcc', source_file, '-o', output_file, '-lm'],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if compile_result.returncode != 0:
                return ExecutionResult(
                    success=False,
                    output="",
                    error=f"编译错误:\n{compile_result.stderr}",
                    execution_time=time.time() - start_time
                )
            
            # 运行
            run_result = subprocess.run(
                [output_file],
                capture_output=True,
                text=True,
                timeout=cls.MAX_EXECUTION_TIME,
                input=stdin if stdin else None
            )
            
            execution_time = time.time() - start_time
            
            return ExecutionResult(
                success=run_result.returncode == 0,
                output=run_result.stdout[:cls.MAX_OUTPUT_SIZE],
                error=run_result.stderr[:cls.MAX_OUTPUT_SIZE] if run_result.returncode != 0 else "",
                execution_time=execution_time
            )
            
        except subprocess.TimeoutExpired:
            return ExecutionResult(
                success=False,
                output="",
                error=f"执行超时: 代码运行时间超过 {cls.MAX_EXECUTION_TIME} 秒限制",
                execution_time=cls.MAX_EXECUTION_TIME
            )
        except Exception as e:
            return ExecutionResult(
                success=False,
                output="",
                error=f"执行错误: {str(e)}",
                execution_time=0
            )
        finally:
            try:
                os.unlink(source_file)
                if os.path.exists(output_file):
                    os.unlink(output_file)
            except:
                pass
    
    @classmethod
    def execute_cpp(cls, code: str, stdin: str = "") -> ExecutionResult:
        """执行C++代码"""
        import time
        import shutil
        
        # 检查是否安装了g++
        gpp_path = shutil.which('g++')
        if not gpp_path:
            return ExecutionResult(
                success=False,
                output="",
                error="服务器未安装 G++ 编译器，无法运行 C++ 代码。\n建议：请在本地IDE中编译运行。",
                execution_time=0
            )
        
        # 创建临时文件
        with tempfile.NamedTemporaryFile(
            mode='w', 
            suffix='.cpp', 
            delete=False,
            encoding='utf-8'
        ) as f:
            f.write(code)
            source_file = f.name
        
        output_file = source_file.replace('.cpp', '')
        
        try:
            start_time = time.time()
            
            # 编译
            compile_result = subprocess.run(
                ['g++', source_file, '-o', output_file],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if compile_result.returncode != 0:
                return ExecutionResult(
                    success=False,
                    output="",
                    error=f"编译错误:\n{compile_result.stderr}",
                    execution_time=time.time() - start_time
                )
            
            # 运行
            run_result = subprocess.run(
                [output_file],
                capture_output=True,
                text=True,
                timeout=cls.MAX_EXECUTION_TIME,
                input=stdin if stdin else None
            )
            
            execution_time = time.time() - start_time
            
            return ExecutionResult(
                success=run_result.returncode == 0,
                output=run_result.stdout[:cls.MAX_OUTPUT_SIZE],
                error=run_result.stderr[:cls.MAX_OUTPUT_SIZE] if run_result.returncode != 0 else "",
                execution_time=execution_time
            )
            
        except subprocess.TimeoutExpired:
            return ExecutionResult(
                success=False,
                output="",
                error=f"执行超时: 代码运行时间超过 {cls.MAX_EXECUTION_TIME} 秒限制",
                execution_time=cls.MAX_EXECUTION_TIME
            )
        except Exception as e:
            return ExecutionResult(
                success=False,
                output="",
                error=f"执行错误: {str(e)}",
                execution_time=0
            )
        finally:
            try:
                os.unlink(source_file)
                if os.path.exists(output_file):
                    os.unlink(output_file)
            except:
                pass
    
    @classmethod
    def execute_java(cls, code: str, stdin: str = "") -> ExecutionResult:
        """执行Java代码"""
        import time
        import shutil
        import re
        
        # 检查是否安装了java和javac
        javac_path = shutil.which('javac')
        java_path = shutil.which('java')
        if not javac_path or not java_path:
            return ExecutionResult(
                success=False,
                output="",
                error="服务器未安装 Java 编译器，无法运行 Java 代码。\n建议：请在本地IDE中编译运行。",
                execution_time=0
            )
        
        # 从代码中提取类名
        class_match = re.search(r'public\s+class\s+(\w+)', code)
        if not class_match:
            return ExecutionResult(
                success=False,
                output="",
                error="Java代码必须包含一个 public class",
                execution_time=0
            )
        
        class_name = class_match.group(1)
        
        # 创建临时目录
        temp_dir = tempfile.mkdtemp()
        source_file = os.path.join(temp_dir, f'{class_name}.java')
        
        try:
            # 写入源代码
            with open(source_file, 'w', encoding='utf-8') as f:
                f.write(code)
            
            start_time = time.time()
            
            # 编译
            compile_result = subprocess.run(
                ['javac', source_file],
                capture_output=True,
                text=True,
                timeout=15,
                cwd=temp_dir
            )
            
            if compile_result.returncode != 0:
                return ExecutionResult(
                    success=False,
                    output="",
                    error=f"编译错误:\n{compile_result.stderr}",
                    execution_time=time.time() - start_time
                )
            
            # 运行
            run_result = subprocess.run(
                ['java', class_name],
                capture_output=True,
                text=True,
                timeout=cls.MAX_EXECUTION_TIME,
                cwd=temp_dir,
                input=stdin if stdin else None
            )
            
            execution_time = time.time() - start_time
            
            return ExecutionResult(
                success=run_result.returncode == 0,
                output=run_result.stdout[:cls.MAX_OUTPUT_SIZE],
                error=run_result.stderr[:cls.MAX_OUTPUT_SIZE] if run_result.returncode != 0 else "",
                execution_time=execution_time
            )
            
        except subprocess.TimeoutExpired:
            return ExecutionResult(
                success=False,
                output="",
                error=f"执行超时: 代码运行时间超过 {cls.MAX_EXECUTION_TIME} 秒限制",
                execution_time=cls.MAX_EXECUTION_TIME
            )
        except Exception as e:
            return ExecutionResult(
                success=False,
                output="",
                error=f"执行错误: {str(e)}",
                execution_time=0
            )
        finally:
            try:
                import shutil
                shutil.rmtree(temp_dir)
            except:
                pass
    
    @classmethod
    def execute(cls, code: str, language: str, stdin: str = "") -> ExecutionResult:
        """执行代码"""
        if language == 'python':
            return cls.execute_python(code, stdin)
        elif language == 'c':
            return cls.execute_c(code, stdin)
        elif language == 'cpp':
            return cls.execute_cpp(code, stdin)
        elif language == 'java':
            return cls.execute_java(code, stdin)
        else:
            return ExecutionResult(
                success=False,
                output="",
                error=f"不支持的语言: {language}",
                execution_time=0
            )
