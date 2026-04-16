import sys, os
sys.path.insert(0, r'E:\DjangoProjects\helloworld\helloworld')
sys.stdout.reconfigure(encoding='utf-8')
os.environ['DJANGO_SETTINGS_MODULE'] = 'helloworld.settings'

import django
django.setup()

try:
    from django.db import connection
    cursor = connection.cursor()
    cursor.execute("SELECT COUNT(*) FROM django_session")
    rows = cursor.fetchall()
    print(f"django_session table exists, {rows[0][0]} rows")
    cursor.execute("SELECT session_key, expire_date FROM django_session LIMIT 5")
    for r in cursor.fetchall():
        print(f"  key={r[0][:20]}... expire={r[1]}")
except Exception as e:
    print(f"Session table error: {e}")
