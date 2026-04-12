import sys
sys.stdout.reconfigure(encoding='utf-8')

with open(r'E:\DjangoProjects\helloworld\helloworld\myApp\views.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

print("=== login function - session handling ===")
in_login = False
for i, line in enumerate(lines):
    if 'def login' in line:
        in_login = True
    if in_login:
        print(i+1, repr(line))
        if 'def ' in line and 'def login' not in line:
            break

print()
print("=== Database: all users and their history counts ===")
import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'helloworld.settings')
os.chdir(r'E:\DjangoProjects\helloworld\helloworld')
django.setup()

from myApp.models import User, History

for u in User.objects.all():
    cnt = History.objects.filter(user=u).count()
    print(f"  User(id={u.id}, username={u.username}): {cnt} history records")
