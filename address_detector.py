#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
地址检测模块
负责智能地址选择和URL管理
"""

import tkinter as tk
import re
import webbrowser
import ttkbootstrap as ttk
from ttkbootstrap.constants import *


class AddressDetector:
    """地址检测器类"""
    
    def __init__(self, gui):
        """初始化地址检测器"""
        self.gui = gui
        self.server_url = ""
        self.detected_urls = []
    
    def select_preferred_url(self):
        """智能选择最合适的地址"""
        if not self.detected_urls:
            return None
        
        self.gui.log_message(f"🔍 检测到的所有地址: {self.detected_urls}", "blue")
        
        # 过滤掉常见的错误端口地址
        filtered_urls = []
        error_ports = [':5184', ':23404', ':3000', ':5173']
        
        for url in self.detected_urls:
            if not any(port in url for port in error_ports):
                filtered_urls.append(url)
        
        if not filtered_urls:
            self.gui.log_message("⚠️ 所有检测到的地址都被过滤，使用备用地址", "yellow")
            filtered_urls = self.detected_urls
        
        # 优先级选择：localhost地址 > 127.0.0.1地址 > 其他地址
        address_lines = filtered_urls
        
        # 优先选择localhost地址
        for url in address_lines:
            if 'localhost' in url:
                self.gui.log_message(f"✅ 选择localhost地址: {url}", "green")
                return url
        
        # 其次选择127.0.0.1地址
        for url in address_lines:
            if '127.0.0.1' in url:
                self.gui.log_message(f"✅ 选择127.0.0.1地址: {url}", "green")
                return url
        
        # 最后选择其他地址
        if address_lines:
            self.gui.log_message(f"✅ 选择备用地址: {address_lines[0]}", "green")
            return address_lines[0]
        
        return None
    
    def set_server_address(self, url):
        """设置服务器地址"""
        if url and url != self.server_url:
            self.server_url = url
            self.gui.log_message(f"🌐 服务器地址已更新: {url}", "green")
            
            # 更新UI
            self.update_ui(url)
    
    def update_ui(self, url):
        """更新UI界面"""
        def update_ui_internal():
            # 更新服务器信息标签
            server_info_text = f"🌐 服务器地址: {url}"
            self.gui.server_info_label.config(text=server_info_text)
            
            # 启用打开浏览器按钮
            self.gui.open_browser_btn.config(state=NORMAL)
            
            # 更新状态
            self.gui.update_status("运行中", "success")
            
            # 更新URL文本框
            self.update_url_textbox(url)
            
            # 记录日志
            self.gui.log_message(f"🚀 服务器已就绪: {url}", "green")
        
        # 在主线程中执行UI更新
        self.gui.root.after(0, update_ui_internal)
    
    def update_url_textbox(self, url):
        """更新URL文本框"""
        # 创建或更新URL文本框
        if not hasattr(self.gui, 'url_frame'):
            # 创建URL显示区域
            self.gui.url_frame = ttk.LabelFrame(self.gui.control_frame, text="🔗 服务器地址", padding=10, bootstyle="info")
            self.gui.url_frame.pack(fill=X, pady=(10, 0))
            
            # URL输入框
            url_input_frame = ttk.Frame(self.gui.url_frame)
            url_input_frame.pack(fill=X)
            
            self.gui.url_entry = ttk.Entry(
                url_input_frame,
                font=("微软雅黑", 9),
                justify=CENTER
            )
            self.gui.url_entry.pack(fill=X, side=LEFT, expand=True, padx=(0, 10))
            
            # 绑定回车事件
            self.gui.url_entry.bind('<Return>', self.open_url_from_textbox)
            
            # 复制按钮
            copy_btn = ttk.Button(
                url_input_frame,
                text="📋 复制",
                command=self.copy_url_to_clipboard,
                bootstyle=(OUTLINE, "round"),
                width=8
            )
            copy_btn.pack(side=RIGHT)
        
        # 更新URL内容
        self.gui.url_entry.delete(0, tk.END)
        self.gui.url_entry.insert(0, url)
    
    def open_url_from_textbox(self, event):
        """从文本框打开URL"""
        url = self.gui.url_entry.get().strip()
        if url:
            self.open_browser(url)
    
    def copy_url_to_clipboard(self):
        """复制URL到剪贴板"""
        url = self.gui.url_entry.get().strip()
        if url:
            self.gui.root.clipboard_clear()
            self.gui.root.clipboard_append(url)
            self.gui.log_message("✅ URL已复制到剪贴板", "green")
    
    def open_browser(self, url=None):
        """打开浏览器"""
        if url is None:
            url = self.server_url
        
        if url:
            try:
                webbrowser.open(url)
                self.gui.log_message(f"🌐 正在打开浏览器: {url}", "blue")
            except Exception as e:
                self.gui.log_message(f"❌ 打开浏览器失败: {e}", "red")
        else:
            self.gui.log_message("❌ 没有可用的服务器地址", "red")