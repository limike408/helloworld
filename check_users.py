import django
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from myApp.models import User

users = User.objects.all().values('username', 'password')
print("数据库中的用户:")
for u in users:
    print(f"  用户名: '{u['username']}', 密码: '{u['password']}'")