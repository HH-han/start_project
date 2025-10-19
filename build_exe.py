#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
智能项目启动工具 - 打包脚本
将GUI启动器打包为可执行的.exe文件
"""

import os
import sys
import subprocess
import shutil
import platform
from pathlib import Path
from datetime import datetime


def check_pyinstaller():
    """检查是否安装了PyInstaller"""
    try:
        import PyInstaller
        print("✅ PyInstaller 已安装")
        return True
    except ImportError:
        print("❌ PyInstaller 未安装，正在安装...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
            print("✅ PyInstaller 安装成功")
            return True
        except subprocess.CalledProcessError:
            print("❌ PyInstaller 安装失败")
            return False


def check_dependencies():
    """检查项目依赖是否安装"""
    required_packages = [
        "tkinter",
        "ttkbootstrap",
        "psutil"
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            if package == "tkinter":
                import tkinter
            elif package == "ttkbootstrap":
                import ttkbootstrap
            elif package == "psutil":
                import psutil
            print(f"✅ {package} 已安装")
        except ImportError:
            missing_packages.append(package)
            print(f"❌ {package} 未安装")
    
    if missing_packages:
        print(f"\n⚠️  正在安装缺失的依赖包...")
        for package in missing_packages:
            if package == "tkinter":
                # tkinter通常是Python内置的，如果缺失可能是Python安装问题
                print("❌ tkinter 是Python内置模块，请检查Python安装")
                return False
            else:
                try:
                    subprocess.check_call([sys.executable, "-m", "pip", "install", package])
                    print(f"✅ {package} 安装成功")
                except subprocess.CalledProcessError:
                    print(f"❌ {package} 安装失败")
                    return False
    
    return True


def create_spec_file():
    """创建PyInstaller spec文件"""
    spec_content = '''# -*- mode: python ; coding: utf-8 -*-

import sys
import os
from pathlib import Path

block_cipher = None

# 项目路径 - 使用当前工作目录
project_dir = Path(os.getcwd())

# 添加项目路径到sys.path
sys.path.insert(0, str(project_dir))

a = Analysis(
    ['launcher.py'],
    pathex=[str(project_dir)],
    binaries=[],
    datas=[
        ('static', 'static'),
    ],
    hiddenimports=[
        'tkinter',
        'ttkbootstrap',
        'psutil',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

# 添加tkinter相关文件
if sys.platform == 'win32':
    a.binaries.extend([
        ('tcl86t.dll', 'C:\\Windows\\System32\\tcl86t.dll', 'BINARY'),
        ('tk86t.dll', 'C:\\Windows\\System32\\tk86t.dll', 'BINARY'),
    ])

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='智能项目启动工具',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=str(project_dir / 'static' / 'start.png'),
)
'''
    
    spec_path = Path(__file__).parent / "智能项目启动工具.spec"
    
    try:
        with open(spec_path, 'w', encoding='utf-8') as f:
            f.write(spec_content)
        print(f"✅ 已创建spec文件: {spec_path}")
        return spec_path
    except Exception as e:
        print(f"❌ 创建spec文件失败: {e}")
        return None


def build_with_spec(spec_path):
    """使用spec文件构建"""
    try:
        cmd = [sys.executable, "-m", "PyInstaller", str(spec_path)]
        
        print("🔨 开始构建.exe文件...")
        print(f"命令: {' '.join(cmd)}")
        
        result = subprocess.run(cmd, check=True, capture_output=True, text=True, encoding='utf-8')
        print("✅ 构建成功完成!")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ 构建失败:")
        if e.stderr:
            print(f"错误输出: {e.stderr}")
        if e.stdout:
            print(f"标准输出: {e.stdout}")
        return False


def build_exe():
    """构建.exe文件"""
    # 项目路径
    project_dir = Path(__file__).parent
    script_path = project_dir / "launcher.py"
    icon_path = project_dir / "static" / "start.png"
    dist_dir = project_dir / "dist"
    build_dir = project_dir / "build"
    
    # 检查必要文件
    if not script_path.exists():
        print(f"❌ 找不到主程序文件: {script_path}")
        # 尝试使用main_launcher.py作为备选
        script_path = project_dir / "main_launcher.py"
        if script_path.exists():
            print(f"✅ 使用备选主程序文件: {script_path}")
        else:
            return False
    
    if not icon_path.exists():
        print(f"❌ 找不到图标文件: {icon_path}")
        print("⚠️  将使用默认图标继续打包")
        icon_path = None
    
    # 检查依赖
    if not check_dependencies():
        return False
    
    # 清理之前的构建文件
    if dist_dir.exists():
        print("🗑️  清理之前的构建文件...")
        shutil.rmtree(dist_dir)
    
    if build_dir.exists():
        shutil.rmtree(build_dir)
    
    # 创建spec文件
    spec_path = create_spec_file()
    if not spec_path:
        return False
    
    # 使用spec文件构建
    if build_with_spec(spec_path):
        # 检查生成的文件
        exe_path = dist_dir / "智能项目启动工具.exe"
        if exe_path.exists():
            file_size = exe_path.stat().st_size / 1024 / 1024
            print(f"📦 生成的.exe文件: {exe_path}")
            print(f"📁 文件大小: {file_size:.2f} MB")
            
            # 复制到项目根目录
            target_path = project_dir / "智能项目启动工具.exe"
            shutil.copy2(exe_path, target_path)
            print(f"📄 已复制到: {target_path}")
            
            # 生成版本信息
            generate_version_info(target_path)
            
            return True
        else:
            print("❌ 未找到生成的.exe文件")
            return False
    
    return False


def generate_version_info(exe_path):
    """生成版本信息文件"""
    version_info = f'''# 智能项目启动工具 - 版本信息
生成时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
文件路径: {exe_path}
文件大小: {exe_path.stat().st_size / 1024 / 1024:.2f} MB
操作系统: {platform.system()} {platform.release()}
Python版本: {platform.python_version()}

功能特性:
- 图形化界面启动器
- 自动检测项目依赖
- 智能选择启动命令
- 实时显示服务器地址
- 自动打开浏览器

依赖包:
- tkinter (GUI框架)
- ttkbootstrap (现代化UI)
- psutil (进程管理)
'''
    
    version_file = Path(__file__).parent / "版本信息.txt"
    
    try:
        with open(version_file, 'w', encoding='utf-8') as f:
            f.write(version_info)
        print(f"📝 已生成版本信息文件: {version_file}")
    except Exception as e:
        print(f"⚠️  生成版本信息文件失败: {e}")


def cleanup():
    """清理临时文件"""
    project_dir = Path(__file__).parent
    
    # 清理spec文件
    spec_path = project_dir / "智能项目启动工具.spec"
    if spec_path.exists():
        try:
            spec_path.unlink()
            print("🗑️  已清理spec文件")
        except Exception as e:
            print(f"⚠️  清理spec文件失败: {e}")
    
    # 清理版本信息文件
    version_file = project_dir / "版本信息.txt"
    if version_file.exists():
        try:
            version_file.unlink()
            print("🗑️  已清理版本信息文件")
        except Exception as e:
            print(f"⚠️  清理版本信息文件失败: {e}")


def main():
    """主函数"""
    print("🚀 智能项目启动工具 - 打包工具")
    print("=" * 60)
    
    # 显示系统信息
    print(f"系统平台: {platform.system()} {platform.release()}")
    print(f"Python版本: {platform.python_version()}")
    print(f"工作目录: {Path(__file__).parent}")
    print()
    
    # 检查PyInstaller
    if not check_pyinstaller():
        return
    
    # 构建.exe文件
    if build_exe():
        print("\n🎉 打包完成!")
        print("✨ 软件信息:")
        print("   名称: 智能项目启动工具.exe")
        print("   主程序: launcher.py")
        print("   图标: static/start.png")
        print("   类型: 单文件可执行程序")
        print("   特性: 无控制台窗口，现代化GUI界面")
        print("   功能: 项目依赖检测、智能启动、地址显示")
    else:
        print("\n💥 打包失败!")
    
    # 清理临时文件
    print("\n🧹 清理临时文件...")
    cleanup()


if __name__ == "__main__":
    main()