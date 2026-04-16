import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'E:\DjangoProjects\helloworld\helloworld\myApp\urls.py'
with open(path, 'rb') as f:
    raw = f.read()

# Remove BOM
if raw.startswith(b'\xef\xbb\xbf'):
    raw = raw[3:]

content = raw.decode('utf-8')

# Normalize line endings
content = content.replace('\r\r\r\n', '\n')

# Add book3d route after visualization
old = "    path('visualization/', views.visualization, name='visualization'),"
new = """    path('visualization/', views.visualization, name='visualization'),
    path('book3d/', views.book3d, name='book3d'),"""

if old in content:
    content = content.replace(old, new)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(content)
    print("urls.py: book3d route added ✓")
else:
    print("ERROR: Could not find visualization path line")
    print(repr(content[:500]))
