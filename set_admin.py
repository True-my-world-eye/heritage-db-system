import os
import django
import sys

# 将后端目录加入 Python 路径，以便能找到项目配置
backend_path = os.path.join(os.path.dirname(__file__), 'heritage_backend')
sys.path.append(backend_path)

# 设置 Django 环境变量
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'heritage_backend.settings')
django.setup()

from system.models import User

def set_admin():
    print("="*50)
    print("  文化遗产系统 - 管理员设置工具")
    print("="*50)
    
    while True:
        username = input("\n请输入要设置为管理员的用户名 (输入 q 退出): ").strip()
        
        if username.lower() == 'q':
            break
            
        if not username:
            continue

        try:
            user = User.objects.get(username=username)
            
            # 1. 设置项目业务角色的管理员权限
            user.userRole = 'admin'
            
            # 2. 设置 Django 内置的管理员权限 (用于访问 Django 自带后台)
            user.is_staff = True
            user.is_superuser = True
            
            user.save()
            
            print(f"✅ 成功！用户 '{username}' 已升级为管理员。")
            print("   - 业务角色: admin")
            print("   - 后台权限: 已开启")
            
        except User.DoesNotExist:
            print(f"❌ 错误：在数据库中找不到用户 '{username}'，请检查用户名是否正确。")
        except Exception as e:
            print(f"❌ 发生未知错误: {e}")

if __name__ == '__main__':
    set_admin()
