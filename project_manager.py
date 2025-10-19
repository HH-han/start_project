#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
项目管理模块
负责项目路径检查、依赖管理、脚本检测等功能
"""

import os
import subprocess
import re


class ProjectManager:
    """项目管理类"""
    
    def __init__(self, gui):
        """初始化项目管理器"""
        self.gui = gui
        self.project_path = ""
        self.available_scripts = []
    
    def check_project_exists(self):
        """检查项目路径是否存在"""
        self.project_path = self.gui.project_path.get()
        
        if not os.path.exists(self.project_path):
            self.gui.log_message(f"❌ 项目路径不存在: {self.project_path}", "red")
            return False
        
        package_json_path = os.path.join(self.project_path, "package.json")
        if not os.path.exists(package_json_path):
            self.gui.log_message(f"❌ package.json文件不存在", "red")
            return False
        
        self.gui.log_message(f"✅ 项目路径有效: {self.project_path}", "green")
        return True
    
    def check_nodejs_installed(self):
        """检查Node.js是否安装"""
        # 检查node命令
        node_check = self.run_command("node --version", shell=True)
        if node_check == 0:
            self.gui.log_message("✅ Node.js已安装", "green")
            return True
        
        # 检查nodejs命令（某些系统可能使用这个）
        nodejs_check = self.run_command("nodejs --version", shell=True)
        if nodejs_check == 0:
            self.gui.log_message("✅ Node.js已安装", "green")
            return True
        
        self.gui.log_message("❌ Node.js未安装，请先安装Node.js", "red")
        self.gui.log_message("💡 请访问 https://nodejs.org 下载并安装Node.js", "yellow")
        
        # 显示弹窗提示
        if hasattr(self.gui, 'show_nodejs_install_dialog'):
            self.gui.show_nodejs_install_dialog()
        
        return False

    def check_package_manager_installed(self):
        """检查包管理器是否安装"""
        # 首先检查Node.js是否安装
        if not self.check_nodejs_installed():
            return False
        
        # 检查npm
        npm_check = self.run_command("npm --version", shell=True)
        if npm_check == 0:
            self.gui.log_message("✅ npm已安装", "green")
            return True
        
        # 检查pnpm
        pnpm_check = self.run_command("pnpm --version", shell=True)
        if pnpm_check == 0:
            self.gui.log_message("✅ pnpm已安装", "green")
            return True
        
        # 检查yarn
        yarn_check = self.run_command("yarn --version", shell=True)
        if yarn_check == 0:
            self.gui.log_message("✅ yarn已安装", "green")
            return True
        
        self.gui.log_message("❌ 未检测到任何包管理器(npm/pnpm/yarn)", "red")
        self.gui.log_message("💡 npm通常随Node.js一起安装，请检查Node.js安装", "yellow")
        return False
    
    def check_and_install_dependencies(self):
        """检查并自动安装项目依赖"""
        project_dir = self.project_path
        
        # 检查node_modules目录是否存在
        node_modules_path = os.path.join(project_dir, "node_modules")
        if os.path.exists(node_modules_path):
            self.gui.log_message("✅ 项目依赖已存在，跳过安装", "green")
            return True
        
        self.gui.log_message("⚠️ 项目依赖未安装，开始自动安装...", "yellow")
        
        # 检查package-lock.json或yarn.lock是否存在
        package_lock_path = os.path.join(project_dir, "package-lock.json")
        yarn_lock_path = os.path.join(project_dir, "yarn.lock")
        pnpm_lock_path = os.path.join(project_dir, "pnpm-lock.yaml")
        
        # 优先使用pnpm，其次是yarn，最后是npm
        if os.path.exists(pnpm_lock_path):
            self.gui.log_message("📦 检测到pnpm锁文件，使用pnpm安装依赖", "blue")
            install_result = self.run_command("pnpm install", shell=True)
        elif os.path.exists(yarn_lock_path):
            self.gui.log_message("🧶 检测到yarn锁文件，使用yarn安装依赖", "blue")
            install_result = self.run_command("yarn install", shell=True)
        else:
            self.gui.log_message("📦 使用npm安装依赖", "blue")
            install_result = self.run_command("npm install", shell=True)
        
        if install_result == 0:
            self.gui.log_message("✅ 依赖安装成功", "green")
            return True
        else:
            self.gui.log_message("❌ 依赖安装失败", "red")
            return False
    
    def detect_available_scripts(self):
        """检测可用的启动脚本"""
        package_json_path = os.path.join(self.project_path, "package.json")
        
        try:
            with open(package_json_path, 'r', encoding='utf-8') as f:
                import json
                package_data = json.load(f)
                
                scripts = package_data.get('scripts', {})
                self.available_scripts = list(scripts.keys())
                
                self.gui.log_message(f"📋 检测到可用脚本: {', '.join(self.available_scripts)}", "blue")
                return self.available_scripts
                
        except Exception as e:
            self.gui.log_message(f"❌ 读取package.json失败: {e}", "red")
            return []
    
    def select_start_command(self, available_scripts):
        """智能选择启动命令"""
        # 优先级：dev > serve > start > 其他
        priority_scripts = ['dev', 'serve', 'start', 'develop', 'server']
        
        for script in priority_scripts:
            if script in available_scripts:
                return f"npm run {script}"
        
        # 如果没有找到优先级脚本，返回第一个可用脚本
        if available_scripts:
            return f"npm run {available_scripts[0]}"
        
        return None
    
    def run_command(self, command, cwd=None, shell=True):
        """执行命令并返回退出码"""
        if cwd is None:
            cwd = self.project_path
        
        try:
            result = subprocess.run(command, shell=shell, cwd=cwd, capture_output=True, text=True)
            return result.returncode
        except Exception as e:
            self.gui.log_message(f"❌ 执行命令失败: {command}, 错误: {e}", "red")
            return -1