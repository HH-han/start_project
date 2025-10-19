#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
命令执行模块
负责执行系统命令和进程管理
"""

import subprocess
import threading
import os
import re
import psutil
import signal
import re


class CommandExecutor:
    """命令执行器类"""
    
    def __init__(self, gui, address_detector=None):
        """初始化命令执行器"""
        self.gui = gui
        self.address_detector = address_detector
        self.process = None
        self.is_running = False
        self.detected_urls = []
    
    def clean_ansi_escape_codes(self, text):
        """清理ANSI转义码"""
        # ANSI转义码正则表达式模式
        ansi_escape = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
        return ansi_escape.sub('', text)
    
    def start_project_thread(self, start_command, project_path=None):
        """启动项目的线程函数"""
        try:
            self.is_running = True
            
            # 设置工作目录
            cwd = project_path if project_path else os.getcwd()
            
            # 启动开发服务器
            self.process = subprocess.Popen(start_command, shell=True, 
                                           stdout=subprocess.PIPE, 
                                           stderr=subprocess.STDOUT,
                                           text=True,
                                           bufsize=1,
                                           universal_newlines=True,
                                           encoding='utf-8',
                                           errors='ignore',
                                           cwd=cwd)
            
            # 启动读取输出线程
            output_thread = threading.Thread(target=self.read_process_output)
            output_thread.daemon = True
            output_thread.start()
            
            return True
            
        except Exception as e:
            self.gui.log_message(f"❌ 启动项目失败: {e}", "red")
            self.is_running = False
            return False
    
    def read_process_output(self):
        """读取进程输出并处理"""
        try:
            for line in iter(self.process.stdout.readline, ''):
                if not line:
                    break
                    
                # 处理输出行
                self.process_output_line(line.strip())
                
        except Exception as e:
            self.gui.log_message(f"❌ 读取进程输出失败: {e}", "red")
    
    def process_output_line(self, line):
        """处理单行输出"""
        # 清理ANSI转义码
        cleaned_line = self.clean_ansi_escape_codes(line)
        
        # 记录清理后的输出
        self.gui.log_message(cleaned_line, "white")
        
        # 检测服务器地址（使用清理后的行）
        self.detect_server_address(cleaned_line)
    
    def detect_server_address(self, line):
        """检测服务器地址"""
        # Vite项目地址检测模式
        vite_local_pattern = r'Local:\s*(https?://[^\s\n`"\']+)'
        vite_network_pattern = r'Network:\s*(https?://[^\s\n`"\']+)'
        
        # 通用服务器地址检测模式
        server_ready_pattern = r'Server\s+ready\s+in\s+\d+ms\s*\(\s*(https?://[^\s\n`"\']+)\)'
        listening_pattern = r'listening\s+on\s+(https?://[^\s\n`"\']+)'
        running_pattern = r'running\s+at\s+(https?://[^\s\n`"\']+)'
        
        # 端口检测模式
        port_pattern = r'(http://localhost:\d+)'
        
        detected_url = None
        
        # 检查Vite Local地址
        local_match = re.search(vite_local_pattern, line)
        if local_match:
            detected_url = local_match.group(1).strip()
            # 去除可能的后缀符号
            detected_url = detected_url.rstrip('`').rstrip('"').rstrip('\'')
            # 将0.0.0.0替换为localhost
            if "0.0.0.0" in detected_url:
                detected_url = detected_url.replace("0.0.0.0", "localhost")
            
            # 收集所有检测到的地址
            if detected_url not in self.detected_urls:
                self.detected_urls.append(detected_url)
                self.gui.log_message(f"🌐 收集到Vite Local地址: {detected_url}", "green")
                # 通知地址检测器更新UI
                if self.address_detector:
                    self.address_detector.set_server_address(detected_url)
        
        # 检查Vite Network地址
        network_match = re.search(vite_network_pattern, line)
        if network_match:
            detected_url = network_match.group(1).strip()
            # 去除可能的后缀符号
            detected_url = detected_url.rstrip('`').rstrip('"').rstrip('\'')
            # 将0.0.0.0替换为localhost
            if "0.0.0.0" in detected_url:
                detected_url = detected_url.replace("0.0.0.0", "localhost")
            
            # 收集所有检测到的地址
            if detected_url not in self.detected_urls:
                self.detected_urls.append(detected_url)
                self.gui.log_message(f"🌐 收集到Vite Network地址: {detected_url}", "green")
                # 通知地址检测器更新UI
                if self.address_detector:
                    self.address_detector.set_server_address(detected_url)
        
        # 检查通用服务器就绪信息
        server_match = re.search(server_ready_pattern, line)
        if server_match:
            detected_url = server_match.group(1).strip()
            # 去除可能的后缀符号
            detected_url = detected_url.rstrip('`').rstrip('"').rstrip('\'')
            
            # 收集所有检测到的地址
            if detected_url not in self.detected_urls:
                self.detected_urls.append(detected_url)
                self.gui.log_message(f"🌐 收集到服务器地址: {detected_url}", "green")
                # 通知地址检测器更新UI
                if self.address_detector:
                    self.address_detector.set_server_address(detected_url)
        
        # 检查监听地址
        listening_match = re.search(listening_pattern, line)
        if listening_match:
            detected_url = listening_match.group(1).strip()
            # 去除可能的后缀符号
            detected_url = detected_url.rstrip('`').rstrip('"').rstrip('\'')
            
            # 收集所有检测到的地址
            if detected_url not in self.detected_urls:
                self.detected_urls.append(detected_url)
                self.gui.log_message(f"🌐 收集到监听地址: {detected_url}", "green")
                # 通知地址检测器更新UI
                if self.address_detector:
                    self.address_detector.set_server_address(detected_url)
        
        # 检查运行地址
        running_match = re.search(running_pattern, line)
        if running_match:
            detected_url = running_match.group(1).strip()
            # 去除可能的后缀符号
            detected_url = detected_url.rstrip('`').rstrip('"').rstrip('\'')
            
            # 收集所有检测到的地址
            if detected_url not in self.detected_urls:
                self.detected_urls.append(detected_url)
                self.gui.log_message(f"🌐 收集到运行地址: {detected_url}", "green")
                # 通知地址检测器更新UI
                if self.address_detector:
                    self.address_detector.set_server_address(detected_url)
        
        # 检查端口地址
        port_match = re.search(port_pattern, line)
        if port_match:
            detected_url = port_match.group(1).strip()
            
            # 收集所有检测到的地址
            if detected_url not in self.detected_urls:
                self.detected_urls.append(detected_url)
                self.gui.log_message(f"🌐 收集到端口地址: {detected_url}", "green")
                # 通知地址检测器更新UI
                if self.address_detector:
                    self.address_detector.set_server_address(detected_url)
    
    def stop_project(self):
        """停止项目"""
        if self.process:
            try:
                # 终止进程
                self.process.terminate()
                self.process.wait(timeout=5)
                self.gui.log_message("✅ 项目已停止", "green")
            except subprocess.TimeoutExpired:
                # 如果进程没有正常终止，强制杀死
                self.process.kill()
                self.process.wait()
                self.gui.log_message("⚠️ 项目被强制终止", "yellow")
            except Exception as e:
                self.gui.log_message(f"❌ 停止项目失败: {e}", "red")
            finally:
                self.process = None
        
        self.is_running = False
        
        # 清理Node.js进程
        self.cleanup_node_processes()
    
    def cleanup_node_processes(self):
        """清理Node.js相关进程"""
        try:
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    # 检查是否是Node.js相关进程
                    if 'node' in proc.info['name'].lower():
                        proc.terminate()
                        self.gui.log_message(f"✅ 清理Node.js进程: {proc.info['pid']}", "green")
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
        except Exception as e:
            self.gui.log_message(f"❌ 清理进程失败: {e}", "red")