import sys
sys.stdout.reconfigure(encoding='utf-8')

with open(r'E:\DjangoProjects\helloworld\helloworld\myApp\templates\collectData.html', 'rb') as f:
    raw = f.read()

lines = raw.split(b'\n')
for i in range(934, min(955, len(lines))):
    if lines[i].strip():
        utf8 = lines[i].decode('utf-8', errors='replace').rstrip()
        gbk = lines[i].decode('gbk', errors='replace').rstrip()
        print(f'{i+1}:')
        print(f'  UTF8: {utf8[:120]}')
        print(f'  GBK:  {gbk[:120]}')
