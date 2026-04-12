import sys
sys.stdout.reconfigure(encoding='utf-8')
path = r'E:\DjangoProjects\helloworld\helloworld\myApp\templates\collectData.html'
with open(path, encoding='utf-8') as f:
    c = f.read()

# Check around subtitle in body
idx = c.find('class="subtitle"')
print("subtitle found:", idx)
print(repr(c[idx:idx+400]))
print()
# Check for debug_info
print("debug_info in template:", 'debug_info' in c)
print("DEBUG in template:", 'DEBUG' in c)
