import sys
sys.stdout.reconfigure(encoding='utf-8')

from myApp.models import User
from utils.getChartData import getUserHistory

user = User.objects.get(username='1')
result = getUserHistory(user)
print(f"Returned {len(result)} books\n")

for i, b in enumerate(result):
    print(f"=== Book {i+1} ===")
    for key in sorted(b.keys()):
        val = b[key]
        print(f"  {key}: {repr(val)[:120]}")
    print()
