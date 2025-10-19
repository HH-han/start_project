#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
工具函数模块
包含通用的工具函数和常量
"""

import os
import subprocess
import threading
import time
from datetime import datetime


def run_command(command, cwd=None, shell=True):
    """执行命令并返回退出码"""
    try:
        result = subprocess.run(command, shell=shell, cwd=cwd, capture_output=True, text=True)
        return result.returncode
    except Exception as e:
        print(f"❌ 执行命令失败: {command}, 错误: {e}")
        return -1


def check_file_exists(file_path):
    """检查文件是否存在"""
    return os.path.exists(file_path)


def get_timestamp():
    """获取当前时间戳"""
    return datetime.now().strftime("%H:%M:%S")


def format_log_message(message, color="white"):
    """格式化日志消息"""
    timestamp = get_timestamp()
    return f"[{timestamp}] {message}"


def is_valid_url(url):
    """检查URL是否有效"""
    import re
    url_pattern = r'^https?://[^\s]+$'
    return re.match(url_pattern, url) is not None


def sanitize_url(url):
    """清理URL，去除多余字符"""
    if url:
        url = url.rstrip('`').rstrip('"').rstrip('\'').strip()
        # 将0.0.0.0替换为localhost
        if "0.0.0.0" in url:
            url = url.replace("0.0.0.0", "localhost")
    return url


def get_project_type(project_path):
    """检测项目类型"""
    package_json_path = os.path.join(project_path, "package.json")
    
    if not os.path.exists(package_json_path):
        return "unknown"
    
    try:
        import json
        with open(package_json_path, 'r', encoding='utf-8') as f:
            package_data = json.load(f)
            
            dependencies = package_data.get('dependencies', {})
            dev_dependencies = package_data.get('devDependencies', {})
            
            # 检查Vue项目
            if 'vue' in dependencies or 'vue' in dev_dependencies:
                return "vue"
            
            # 检查React项目
            if 'react' in dependencies or 'react' in dev_dependencies:
                return "react"
            
            # 检查Angular项目
            if '@angular/core' in dependencies or '@angular/core' in dev_dependencies:
                return "angular"
            
            # 检查Next.js项目
            if 'next' in dependencies or 'next' in dev_dependencies:
                return "nextjs"
            
            # 检查Nuxt.js项目
            if 'nuxt' in dependencies or 'nuxt' in dev_dependencies:
                return "nuxtjs"
            
            return "nodejs"
            
    except Exception as e:
        print(f"❌ 检测项目类型失败: {e}")
        return "unknown"


def get_preferred_package_manager(project_path):
    """获取首选的包管理器"""
    pnpm_lock_path = os.path.join(project_path, "pnpm-lock.yaml")
    yarn_lock_path = os.path.join(project_path, "yarn.lock")
    package_lock_path = os.path.join(project_path, "package-lock.json")
    
    if os.path.exists(pnpm_lock_path):
        return "pnpm"
    elif os.path.exists(yarn_lock_path):
        return "yarn"
    elif os.path.exists(package_lock_path):
        return "npm"
    else:
        return "npm"  # 默认使用npm


def validate_project_path(project_path):
    """验证项目路径"""
    if not os.path.exists(project_path):
        return False, "项目路径不存在"
    
    package_json_path = os.path.join(project_path, "package.json")
    if not os.path.exists(package_json_path):
        return False, "package.json文件不存在"
    
    return True, "项目路径有效"


def cleanup_processes(process_name):
    """清理指定名称的进程"""
    try:
        import psutil
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                if process_name.lower() in proc.info['name'].lower():
                    proc.terminate()
                    print(f"✅ 清理进程: {proc.info['pid']}")
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
    except ImportError:
        print("⚠️ psutil模块未安装，无法清理进程")


def is_port_in_use(port):
    """检查端口是否被占用"""
    import socket
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(1)
            result = s.connect_ex(('localhost', port))
            return result == 0
    except Exception:
        return False


def find_available_port(start_port=3000, max_port=9000):
    """查找可用的端口"""
    for port in range(start_port, max_port + 1):
        if not is_port_in_use(port):
            return port
    return None