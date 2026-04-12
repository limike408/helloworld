import sys
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'E:\DjangoProjects\helloworld\helloworld')
import os
os.environ['DJANGO_SETTINGS_MODULE'] = 'helloworld.settings'

import django
django.setup()

# Simulate what getUserHistory does
from myApp.models import User, History
from utils.getChartData import getUserHistory

# Get user '1'
try:
    user = User.objects.get(username='1')
    print(f"User: {user.username} (id={user.id})")
    
    # Get History
    hist = History.objects.filter(user=user)
    print(f"History count: {hist.count()}")
    for h in hist:
        print(f"  novelId={h.novelId}")
    
    # Call getUserHistory
    result = getUserHistory(user)
    print(f"\ngetUserHistory returned {len(result)} books")
    
    # Check fields for each book
    if result:
        print("\nFirst book fields:")
        b = result[0]
        for key in b:
            val = b[key]
            if val:
                print(f"  {key}: {str(val)[:80]}")
            else:
                print(f"  {key}: (empty/None)")
    else:
        print("Result is empty list!")
    
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
