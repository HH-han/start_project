#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
项目启动器 - 模块化重构版本
"""

import tkinter as tk
import ttkbootstrap as ttk
from main_launcher import MoonTVLauncher

def main():
    """主函数"""
    # 创建启动器实例
    launcher = MoonTVLauncher()
    
    # 运行启动器
    launcher.run()

if __name__ == "__main__":
    main()