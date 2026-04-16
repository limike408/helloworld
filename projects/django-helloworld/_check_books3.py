import sys
sys.stdout.reconfigure(encoding='utf-8')

from myApp.models import User, History
from utils.getChartData import getUserHistory

user = User.objects.get(username='1')
print(f"User: {user.username} (id={user.id})")
hist = History.objects.filter(user=user)
print(f"History count: {hist.count()}")
for h in hist:
    print(f"  novelId={h.novelId}, count={h.count}")

result = getUserHistory(user)
print(f"\ngetUserHistory returned {len(result)} books")

if result:
    print("\nFirst book - all fields:")
    b = result[0]
    for key in sorted(b.keys()):
        val = b[key]
        if val is not None and str(val).strip():
            print(f"  {key}: {str(val)[:100]}")
        else:
            print(f"  {key}: (empty/None)")
    if len(result) > 1:
        print("\nSecond book - all fields:")
        b2 = result[1]
        for key in sorted(b2.keys()):
            val = b2[key]
            if val is not None and str(val).strip():
                print(f"  {key}: {str(val)[:100]}")
            else:
                print(f"  {key}: (empty/None)")
else:
    print("Result is empty!")
