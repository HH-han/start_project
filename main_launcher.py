#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GUI启动器 - 模块化版本
带有图形界面的项目启动工具
"""

import threading
import os
import sys
import time
import subprocess
from datetime import datetime

# 导入自定义模块
from gui import GUI
from project_manager import ProjectManager
from command_executor import CommandExecutor
from address_detector import AddressDetector


class MoonTVLauncher:
    """启动器主类"""
    
    def __init__(self):
        """初始化启动器"""
        # 初始化GUI
        self.gui = GUI()
        
        # 初始化各个模块
        self.project_manager = ProjectManager(self.gui)
        self.address_detector = AddressDetector(self.gui)
        self.command_executor = CommandExecutor(self.gui, self.address_detector)
        
        # 设置GUI事件处理
        self.setup_gui_handlers()
        
        # 初始化状态变量
        self.is_running = False
        self.process = None
        self.detected_urls = []
    
    def setup_gui_handlers(self):
        """设置GUI事件处理器"""
        # 重写GUI的方法，连接到主启动器
        self.gui.start_project = self.start_project
        self.gui.stop_project = self.stop_project
        self.gui.open_browser = self.open_browser
        self.gui.on_closing = self.on_closing
        
        # 设置地址检测器的GUI引用
        self.address_detector.gui = self.gui
        
        # 设置命令执行器的GUI引用
        self.command_executor.gui = self.gui
    
    def start_project(self):
        """启动项目"""
        if self.is_running:
            self.gui.log_message("⚠️ 项目已在运行中", "yellow")
            return
        
        # 清空检测到的地址列表
        self.detected_urls = []
        self.command_executor.detected_urls = []
        self.address_detector.detected_urls = []
        
        # 禁用启动按钮，启用停止按钮
        self.gui.start_btn.config(state="disabled")
        self.gui.stop_btn.config(state="normal")
        
        # 启动项目线程
        project_thread = threading.Thread(target=self.start_project_thread)
        project_thread.daemon = True
        project_thread.start()
    
    def start_project_thread(self):
        """启动项目的线程函数"""
        try:
            self.is_running = True
            
            # 步骤1: 检查项目
            self.gui.update_progress(5, "检查项目路径...")
            if not self.project_manager.check_project_exists():
                self.gui.update_progress(0, "项目检查失败")
                self.is_running = False
                self.gui.start_btn.config(state="normal")
                self.gui.stop_btn.config(state="disabled")
                return
            
            # 步骤2: 检查包管理器
            self.gui.update_progress(15, "检查包管理器...")
            self.gui.log_message("检查包管理器是否安装...", "blue")
            
            if not self.project_manager.check_package_manager_installed():
                self.gui.log_message("请先安装Node.js和npm/pnpm/yarn", "red")
                self.gui.update_progress(0, "包管理器检查失败")
                self.is_running = False
                self.gui.start_btn.config(state="normal")
                self.gui.stop_btn.config(state="disabled")
                return
            
            # 步骤3: 检查并安装依赖
            self.gui.update_progress(25, "检查项目依赖...")
            self.gui.log_message("检查项目依赖是否已安装...", "blue")
            
            if not self.project_manager.check_and_install_dependencies():
                self.gui.update_progress(0, "依赖安装失败")
                self.is_running = False
                self.gui.start_btn.config(state="normal")
                self.gui.stop_btn.config(state="disabled")
                return
            
            # 步骤4: 检测可用脚本
            self.gui.update_progress(50, "检测启动脚本...")
            available_scripts = self.project_manager.detect_available_scripts()
            
            # 智能选择启动命令
            start_command = self.project_manager.select_start_command(available_scripts)
            
            if not start_command:
                self.gui.log_message("❌ 未找到可用的启动脚本，请检查package.json", "red")
                self.gui.update_progress(0, "启动脚本缺失")
                self.is_running = False
                self.gui.start_btn.config(state="normal")
                self.gui.stop_btn.config(state="disabled")
                return
            
            self.gui.log_message(f"📦 使用启动命令: {start_command}", "green")
            
            # 步骤5: 启动开发服务器
            self.gui.update_progress(75, "启动开发服务器...")
            
            # 使用命令执行器启动项目
            if self.command_executor.start_project_thread(start_command, self.project_manager.project_path):
                self.gui.update_progress(100, "服务器启动成功")
                self.gui.update_status("运行中", "success")
            else:
                self.gui.update_progress(0, "服务器启动失败")
                self.is_running = False
                self.gui.start_btn.config(state="normal")
                self.gui.stop_btn.config(state="disabled")
                
        except Exception as e:
            self.gui.log_message(f"❌ 启动项目失败: {e}", "red")
            self.gui.update_progress(0, "启动失败")
            self.is_running = False
            self.gui.start_btn.config(state="normal")
            self.gui.stop_btn.config(state="disabled")
    
    def stop_project(self):
        """停止项目"""
        if not self.is_running:
            self.gui.log_message("⚠️ 项目未在运行", "yellow")
            return
        
        # 使用命令执行器停止项目
        self.command_executor.stop_project()
        
        # 更新状态
        self.is_running = False
        self.gui.start_btn.config(state="normal")
        self.gui.stop_btn.config(state="disabled")
        self.gui.open_browser_btn.config(state="disabled")
        self.gui.update_status("已停止", "secondary")
        self.gui.update_progress(0, "项目已停止")
    
    def open_browser(self):
        """打开浏览器"""
        # 使用地址检测器打开浏览器
        self.address_detector.open_browser()
    
    def on_closing(self):
        """窗口关闭事件"""
        if self.is_running:
            self.stop_project()
        
        # 清理资源
        if hasattr(self.command_executor, 'process') and self.command_executor.process:
            self.command_executor.process.terminate()
        
        # 关闭窗口
        self.gui.root.destroy()
    
    def run(self):
        """运行启动器"""
        self.gui.run()


def main():
    """主函数"""
    try:
        app = MoonTVLauncher()
        app.run()
    except Exception as e:
        print(f"GUI启动失败: {e}")
        # 如果GUI启动失败，尝试使用命令行版本
        fallback_launcher()


def fallback_launcher():
    """备用命令行启动器"""
    print("GUI启动失败，使用命令行版本...")
    
    project_path = r"D:"
    
    if not os.path.exists(project_path):
        print(f"错误：项目目录不存在 - {project_path}")
        return
    
    if not os.path.exists(os.path.join(project_path, "package.json")):
        print(f"错误：package.json文件不存在")
        return
    
    print(f"启动项目: {project_path}")
    
    try:
        # 切换到项目目录
        os.chdir(project_path)
        
        # 启动项目
        subprocess.run("npm run dev", shell=True, check=True)
        
    except Exception as e:
        print(f"启动失败: {e}")


if __name__ == "__main__":
    main()