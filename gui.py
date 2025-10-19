#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GUI界面模块
负责创建和管理图形用户界面
"""

import tkinter as tk
from tkinter import ttk
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from ttkbootstrap.dialogs import Messagebox
from datetime import datetime
import webbrowser


class GUI:
    """GUI界面类"""
    
    def __init__(self):
        """初始化GUI界面"""
        # 创建主窗口
        self.root = ttk.Window(
            title="🚀项目启动器 - 智能开发环境",
            themename="cosmo",
            size=(1000, 1080),
            position=(100, 100),
            resizable=(True, True)
        )
        self.root.protocol("WM_DELETE_WINDOW", self._on_closing)
        
        # 设置窗口圆角样式
        self.root.attributes('-alpha', 0.95)  # 轻微透明效果
        
        # 窗口居中显示
        self.center_window()
        
        # 初始化UI组件变量
        self.project_path = tk.StringVar(value=r"D:")
        self.is_running = False
        self.server_url = ""
        
        # 创建UI组件
        self.setup_ui()
    
    def center_window(self):
        """窗口居中显示"""
        self.root.update_idletasks()
        width = 1000
        height = 1080
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry('{}x{}+{}+{}'.format(width, height, x, y))
    def show_nodejs_install_dialog(self):
        """显示Node.js安装提示对话框"""
        # 创建自定义对话框窗口
        dialog = ttk.Toplevel(self.root)
        dialog.title("Node.js未安装")
        dialog.geometry("500x300")
        dialog.resizable(False, False)
        dialog.transient(self.root)  # 设置为模态对话框
        dialog.grab_set()  # 获取焦点
        
        # 窗口居中
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (500 // 2)
        y = (dialog.winfo_screenheight() // 2) - (300 // 2)
        dialog.geometry(f"500x300+{x}+{y}")
        
        # 设置窗口样式
        dialog.attributes('-alpha', 0.98)
        
        # 主容器
        main_frame = ttk.Frame(dialog, padding=20)
        main_frame.pack(fill=BOTH, expand=True)
        
        # 图标和标题
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=X, pady=(0, 15))
        
        # 错误图标
        error_icon = ttk.Label(
            header_frame, 
            text="❌", 
            font=("微软雅黑", 24),
            bootstyle=DANGER
        )
        error_icon.pack(side=LEFT, padx=(0, 15))
        
        # 标题
        title_label = ttk.Label(
            header_frame,
            text="Node.js未安装",
            font=("微软雅黑", 16, "bold"),
            bootstyle=DANGER
        )
        title_label.pack(side=LEFT)
        
        # 内容区域
        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill=BOTH, expand=True)
        
        # 说明文本
        message_text = """
检测到您的系统未安装Node.js，这是运行JavaScript项目所必需的。

Node.js是一个开源的、跨平台的JavaScript运行时环境，
用于构建服务器端和网络应用程序。

请访问Node.js官方网站下载并安装最新版本：
        """
        
        message_label = ttk.Label(
            content_frame,
            text=message_text,
            font=("微软雅黑", 10),
            justify=LEFT,
            bootstyle=SECONDARY
        )
        message_label.pack(fill=X, pady=(0, 10))
        
        # 官网链接
        url_frame = ttk.Frame(content_frame)
        url_frame.pack(fill=X, pady=(0, 20))
        
        url_label = ttk.Label(
            url_frame,
            text="🌐 官方网站: https://nodejs.org",
            font=("微软雅黑", 10, "bold"),
            bootstyle=INFO,
            cursor="hand2"
        )
        url_label.pack(side=LEFT)
        url_label.bind("<Button-1>", lambda e: webbrowser.open("https://nodejs.org"))
        
        # 按钮区域
        button_frame = ttk.Frame(content_frame)
        button_frame.pack(fill=X)
        
        # 打开官网按钮
        open_btn = ttk.Button(
            button_frame,
            text="🌐 打开Node.js官网",
            command=lambda: webbrowser.open("https://nodejs.org"),
            bootstyle=(PRIMARY, "outline"),
            width=15
        )
        open_btn.pack(side=LEFT, padx=(0, 10))
        
        # 关闭按钮
        close_btn = ttk.Button(
            button_frame,
            text="关闭",
            command=dialog.destroy,
            bootstyle=SECONDARY,
            width=10
        )
        close_btn.pack(side=RIGHT)
        
        # 安装说明
        install_note = ttk.Label(
            content_frame,
            text="💡 安装完成后请重启此应用程序",
            font=("微软雅黑", 9),
            bootstyle=WARNING
        )
        install_note.pack(fill=X, pady=(10, 0))
        
        # 绑定回车键关闭对话框
        dialog.bind('<Return>', lambda e: dialog.destroy())
        dialog.bind('<Escape>', lambda e: dialog.destroy())
        
        # 等待对话框关闭
        self.root.wait_window(dialog)
    
    def setup_ui(self):
        """设置用户界面"""
        # 创建主框架
        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.pack(fill=BOTH, expand=True)
        
        # 标题区域
        self.setup_title_area(main_frame)
        
        # 项目路径输入区域
        self.setup_path_area(main_frame)
        
        # 控制按钮区域
        self.setup_control_area(main_frame)
        
        # 进度显示区域
        self.setup_progress_area(main_frame)
        
        # 控制台输出区域
        self.setup_console_area(main_frame)
    
    def setup_title_area(self, parent):
        """设置标题区域"""
        title_frame = ttk.Frame(parent)
        title_frame.pack(fill=X, pady=(0, 25))
        
        # 主标题
        title_label = ttk.Label(
            title_frame, 
            text="项目启动器",
            font=("微软雅黑", 18, "bold"),
            bootstyle=PRIMARY
        )
        title_label.pack(side=LEFT)
        
        # 副标题
        subtitle_label = ttk.Label(
            title_frame,
            text="智能开发环境启动工具",
            font=("微软雅黑", 10),
            bootstyle=SECONDARY
        )
        subtitle_label.pack(side=RIGHT, padx=(0, 10))
    
    def setup_path_area(self, parent):
        """设置项目路径区域"""
        path_frame = ttk.LabelFrame(parent, text="📁 项目路径设置", padding=15, bootstyle="info")
        path_frame.pack(fill=X, pady=(0, 15))
        
        # 路径输入行
        path_input_frame = ttk.Frame(path_frame)
        path_input_frame.pack(fill=X, pady=(5, 0))
        
        path_label = ttk.Label(path_input_frame, text="项目路径:", font=("微软雅黑", 10, "bold"))
        path_label.pack(side=LEFT, padx=(0, 10))
        
        self.path_entry = ttk.Entry(
            path_input_frame, 
            textvariable=self.project_path, 
            width=60,
            font=("微软雅黑", 9)
        )
        self.path_entry.pack(side=LEFT, fill=X, expand=True, padx=(0, 10))
        
        self.browse_btn = ttk.Button(
            path_input_frame, 
            text="📂 浏览", 
            command=self.browse_project,
            bootstyle=(OUTLINE, "round"),
            width=8
        )
        self.browse_btn.pack(side=LEFT)
        
        # 路径提示
        path_hint_label = ttk.Label(
            path_frame, 
            text="请选择或输入项目的根目录路径",
            font=("微软雅黑", 8),
            bootstyle=SECONDARY
        )
        path_hint_label.pack(fill=X, pady=(5, 0))
    
    def setup_control_area(self, parent):
        """设置控制按钮区域"""
        self.control_frame = ttk.LabelFrame(parent, text="🚀 项目控制", padding=15, bootstyle="primary")
        self.control_frame.pack(fill=X, pady=(0, 20))
        
        # 按钮容器
        button_container = ttk.Frame(self.control_frame)
        button_container.pack(fill=X)
        
        self.start_btn = ttk.Button(
            button_container, 
            text="▶️ 启动项目", 
            command=lambda: self.start_project() if hasattr(self, 'start_project') else None,
            bootstyle=(SUCCESS, "outline", "round"),
            width=12
        )
        self.start_btn.pack(side=LEFT, padx=(0, 15))
        
        self.stop_btn = ttk.Button(
            button_container, 
            text="⏹️ 停止项目", 
            command=lambda: self.stop_project() if hasattr(self, 'stop_project') else None,
            bootstyle=(DANGER, "outline", "round"),
            state=DISABLED,
            width=12
        )
        self.stop_btn.pack(side=LEFT, padx=(0, 15))
        
        self.open_browser_btn = ttk.Button(
            button_container, 
            text="🌐 打开浏览器", 
            command=lambda: self.open_browser() if hasattr(self, 'open_browser') else None,
            bootstyle=(INFO, "outline", "round"),
            width=12,
            state=DISABLED
        )
        self.open_browser_btn.pack(side=LEFT)
        
        # 状态指示器
        status_frame = ttk.Frame(self.control_frame)
        status_frame.pack(fill=X, pady=(10, 0))
        
        self.status_indicator = ttk.Label(
            status_frame,
            text="● 就绪",
            font=("微软雅黑", 9),
            bootstyle="success"
        )
        self.status_indicator.pack(side=LEFT)
        
        # 服务器信息显示区域
        server_info_frame = ttk.Frame(self.control_frame)
        server_info_frame.pack(fill=X, pady=(10, 0))
        
        # 服务器信息标签
        self.server_info_label = ttk.Label(
            server_info_frame,
            text="🌐 服务器地址: 未启动",
            font=("微软雅黑", 10),
            bootstyle="info"
        )
        self.server_info_label.pack(side=LEFT)
    
    def setup_progress_area(self, parent):
        """设置进度显示区域"""
        progress_frame = ttk.LabelFrame(parent, text="📊 启动进度", padding=15, bootstyle="success")
        progress_frame.pack(fill=X, pady=(0, 20))
        
        # 进度条容器
        progress_container = ttk.Frame(progress_frame)
        progress_container.pack(fill=X, pady=(5, 0))
        
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(
            progress_container,
            variable=self.progress_var,
            maximum=100,
            bootstyle=(SUCCESS, "striped")
        )
        self.progress_bar.pack(fill=X, side=LEFT, expand=True)
        
        # 百分比显示
        self.progress_percent = ttk.Label(
            progress_container,
            text="0%",
            font=("微软雅黑", 9, "bold"),
            bootstyle="success",
            width=4
        )
        self.progress_percent.pack(side=RIGHT, padx=(10, 0))
        
        # 进度描述
        self.status_label = ttk.Label(
            progress_frame,
            text="🔄 等待启动命令...",
            font=("微软雅黑", 9),
            bootstyle=SECONDARY
        )
        self.status_label.pack(fill=X, pady=(8, 0))
    
    def setup_console_area(self, parent):
        """设置控制台输出区域"""
        console_frame = ttk.LabelFrame(parent, text="📝 控制台输出", padding=15, bootstyle="dark")
        console_frame.pack(fill=BOTH, expand=True, pady=(0, 20))
        
        # 控制台工具栏
        console_toolbar = ttk.Frame(console_frame)
        console_toolbar.pack(fill=X, pady=(0, 10))
        
        console_title = ttk.Label(
            console_toolbar,
            text="实时日志输出",
            font=("微软雅黑", 10, "bold"),
            bootstyle="inverse-dark"
        )
        console_title.pack(side=LEFT)
        
        # 控制按钮
        clear_btn = ttk.Button(
            console_toolbar,
            text="🗑️ 清空",
            command=self.clear_console,
            bootstyle=(OUTLINE, "round"),
            width=8
        )
        clear_btn.pack(side=RIGHT)
        
        # 创建文本框和滚动条
        console_text_frame = ttk.Frame(console_frame)
        console_text_frame.pack(fill=BOTH, expand=True)
        
        self.console_text = tk.Text(
            console_text_frame,
            wrap=tk.WORD,
            font=("Consolas", 9),
            bg="#1e1e1e",
            fg="#d4d4d4",
            insertbackground="white",
            selectbackground="#264f78",
            padx=10,
            pady=10
        )
        
        # 滚动条
        console_scrollbar = ttk.Scrollbar(console_text_frame, orient=VERTICAL, command=self.console_text.yview)
        self.console_text.configure(yscrollcommand=console_scrollbar.set)
        
        self.console_text.pack(side=LEFT, fill=BOTH, expand=True)
        console_scrollbar.pack(side=RIGHT, fill=Y)
    
    def browse_project(self):
        """浏览选择项目路径"""
        from tkinter import filedialog
        path = filedialog.askdirectory(title="选择项目目录")
        if path:
            self.project_path.set(path)
    
    def clear_console(self):
        """清空控制台"""
        self.console_text.delete(1.0, tk.END)
        self.log_message("🗑️ 控制台已清空", "white")
    
    def update_status(self, status, style="success"):
        """更新状态指示器"""
        self.status_indicator.config(text=f"● {status}", bootstyle=style)
    
    def log_message(self, message, color="white"):
        """在控制台输出消息"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        color_tags = {
            "white": "white",
            "green": "green",
            "red": "red",
            "yellow": "yellow",
            "blue": "blue"
        }
        
        tag = color_tags.get(color, "white")
        
        self.console_text.insert(tk.END, f"[{timestamp}] {message}\n", tag)
        self.console_text.see(tk.END)
    
    def update_progress(self, value, status):
        """更新进度条"""
        self.progress_var.set(value)
        self.progress_percent.config(text=f"{int(value)}%")
        self.status_label.config(text=status)
    
    def start_project(self):
        """启动项目（需要由主模块实现）"""
        pass
    
    def stop_project(self):
        """停止项目（需要由主模块实现）"""
        pass
    
    def open_browser(self):
        """打开浏览器（需要由主模块实现）"""
        pass
    
    def _on_closing(self):
        """窗口关闭事件处理"""
        # 动态调用正确的on_closing方法
        if hasattr(self, 'on_closing') and callable(self.on_closing):
            self.on_closing()
        else:
            # 如果没有设置on_closing方法，直接关闭窗口
            self.root.destroy()
    
    def on_closing(self):
        """窗口关闭事件（需要由主模块实现）"""
        pass
    
    def run(self):
        """运行GUI主循环"""
        self.root.mainloop()