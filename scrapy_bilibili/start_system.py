#!/usr/bin/env python3
"""
一键启动 Bilibili 爬虫系统
启动前端、后端、爬虫进程
"""

import subprocess
import time
import sys
import os
from pathlib import Path

def print_banner():
    """打印欢迎横幅"""
    print("""
╔════════════════════════════════════════════════════════════╗
║                                                            ║
║         🎉 Bilibili 爬虫系统 - 一键启动脚本               ║
║                                                            ║
║    完整的前端 + 后端 + 数据库爬虫系统                      ║
║                                                            ║
╚════════════════════════════════════════════════════════════╝
    """)

def print_section(title):
    """打印分段标题"""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")

def run_command(cmd, description, cwd=None, background=False):
    """运行命令"""
    print(f"🔧 {description}")
    print(f"   命令: {cmd}")
    
    try:
        if background:
            # 后台运行
            if sys.platform == 'win32':
                # Windows
                subprocess.Popen(
                    cmd,
                    cwd=cwd,
                    shell=True,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE
                )
            else:
                # Linux/Mac
                subprocess.Popen(
                    cmd,
                    cwd=cwd,
                    shell=True,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    preexec_fn=os.setsid
                )
            print(f"   ✅ 已启动 (后台运行)\n")
            return True
        else:
            # 前台运行
            result = subprocess.run(cmd, cwd=cwd, shell=True)
            if result.returncode == 0:
                print(f"   ✅ 成功\n")
                return True
            else:
                print(f"   ❌ 失败\n")
                return False
    except Exception as e:
        print(f"   ❌ 错误: {str(e)}\n")
        return False

def main():
    """主函数"""
    print_banner()
    
    # 获取项目根目录
    root_dir = Path(__file__).parent
    os.chdir(root_dir)
    
    # 获取 Python 路径
    python_exec = sys.executable
    print(f"📍 Python: {python_exec}")
    print(f"📍 项目路径: {root_dir}\n")
    
    # 选择启动模式
    print("请选择启动模式:")
    print("  1️⃣  完整启动 (前端 + 后端 + 爬虫)")
    print("  2️⃣  启动前端和后端 (仅展示数据)")
    print("  3️⃣  仅启动前端")
    print("  4️⃣  仅启动后端")
    print("  5️⃣  运行爬虫 (爬取数据)")
    print("  0️⃣  退出")
    
    choice = input("\n请输入选择 (0-5): ").strip()
    
    if choice == '0':
        print("\n👋 再见!")
        return
    
    if choice in ['1', '2', '3', '4', '5']:
        # 检查环境
        print_section("🔍 环境检查")
        
        # 检查 Node.js
        if choice in ['1', '2', '3']:
            try:
                result = subprocess.run([
                    'node', '--version'
                ], capture_output=True, text=True)
                print(f"✅ Node.js: {result.stdout.strip()}")
            except:
                print("❌ Node.js 未安装")
                return
        
        # 检查 npm
        if choice in ['1', '2', '3']:
            try:
                result = subprocess.run([
                    'npm', '--version'
                ], capture_output=True, text=True)
                print(f"✅ npm: {result.stdout.strip()}")
            except:
                print("❌ npm 未安装")
                return
        
        # 检查数据库
        db_path = root_dir / 'bilibili.db'
        if db_path.exists():
            print(f"✅ 数据库: {db_path} (已存在)")
        else:
            print(f"⚠️  数据库: {db_path} (不存在，爬虫将创建)")
        
        print()
        
        # 启动相应服务
        if choice == '1':
            # 完整启动
            print_section("🚀 启动所有服务")
            
            # 1. 启动后端
            run_command(
                f'{python_exec} backend/app.py',
                '启动 Flask API 服务',
                cwd=root_dir,
                background=True
            )
            time.sleep(2)
            
            # 2. 启动前端
            run_command(
                'npm run dev',
                '启动 Vue3 前端应用',
                cwd=root_dir / 'frontend',
                background=True
            )
            time.sleep(3)
            
            # 3. 提示爬虫
            print_section("💡 提示")
            print("🎉 前端和后端已启动！")
            print()
            print("📍 前端地址: http://localhost:5173")
            print("📍 后端地址: http://localhost:5000")
            print()
            print("如需爬取数据，请在新终端运行:")
            print(f"  cd {root_dir}")
            print(f"  {python_exec} crawl_real_data.py")
            print()
            print("⏳ 等待服务启动... (按 Ctrl+C 退出)")
            print()
            
            # 保持程序运行
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                print("\n\n👋 系统已关闭")
        
        elif choice == '2':
            # 启动前端和后端
            print_section("🚀 启动前端和后端")
            
            # 1. 启动后端
            run_command(
                f'{python_exec} backend/app.py',
                '启动 Flask API 服务',
                cwd=root_dir,
                background=True
            )
            time.sleep(2)
            
            # 2. 启动前端
            run_command(
                'npm run dev',
                '启动 Vue3 前端应用',
                cwd=root_dir / 'frontend',
                background=True
            )
            time.sleep(3)
            
            # 3. 显示信息
            print_section("✅ 启动完成")
            print("📍 前端地址: http://localhost:5173")
            print("📍 后端地址: http://localhost:5000")
            print()
            print("⏳ 等待服务启动... (按 Ctrl+C 退出)")
            print()
            
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                print("\n\n👋 系统已关闭")
        
        elif choice == '3':
            # 仅启动前端
            print_section("🚀 启动前端")
            
            # 检查并安装依赖
            print("📦 检查 npm 依赖...")
            npm_list_path = root_dir / 'frontend' / 'node_modules'
            if not npm_list_path.exists():
                print("⚙️  首次启动，安装依赖...")
                run_command(
                    'npm install',
                    '安装 npm 依赖',
                    cwd=root_dir / 'frontend'
                )
            
            run_command(
                'npm run dev',
                '启动 Vue3 前端应用',
                cwd=root_dir / 'frontend',
                background=True
            )
            time.sleep(3)
            
            print_section("✅ 前端已启动")
            print("📍 前端地址: http://localhost:5173")
            print()
            
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                print("\n\n👋 前端已关闭")
        
        elif choice == '4':
            # 仅启动后端
            print_section("🚀 启动后端")
            
            run_command(
                f'{python_exec} backend/app.py',
                '启动 Flask API 服务',
                cwd=root_dir,
                background=True
            )
            time.sleep(2)
            
            print_section("✅ 后端已启动")
            print("📍 后端地址: http://localhost:5000")
            print("📍 API 文档: http://localhost:5000/api/")
            print()
            
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                print("\n\n👋 后端已关闭")
        
        elif choice == '5':
            # 运行爬虫
            print_section("🚀 运行爬虫")
            
            print("选择爬虫操作:")
            print("  1️⃣  爬取默认关键词 (Python, Vue3)")
            print("  2️⃣  自定义关键词")
            print("  0️⃣  返回主菜单")
            
            crawl_choice = input("\n请输入选择 (0-2): ").strip()
            
            if crawl_choice == '1':
                print()
                run_command(
                    f'{python_exec} crawl_real_data.py',
                    '运行爬虫脚本',
                    cwd=root_dir
                )
            elif crawl_choice == '2':
                keywords = input("请输入关键词 (逗号分隔，如: Python,Vue3,React): ").strip()
                if keywords:
                    # 创建临时爬虫脚本
                    print(f"\n🔍 准备爬取: {keywords}")
                    # 这里可以实现自定义爬虫逻辑
                    print("⚠️  请编辑 crawl_real_data.py 的 keywords 列表")
                else:
                    print("❌ 关键词不能为空")
            
            print()
            input("按 Enter 返回主菜单...")
            main()
    else:
        print("\n❌ 无效选择")
        main()

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 已退出")
    except Exception as e:
        print(f"\n❌ 发生错误: {str(e)}")
