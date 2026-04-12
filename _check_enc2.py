with open(r'E:\DjangoProjects\helloworld\helloworld\myApp\templates\collectData.html', 'rb') as f:
    raw = f.read()

lines = raw.split(b'\n')
out = []
for i in range(934, min(955, len(lines))):
    if lines[i].strip():
        utf8 = lines[i].decode('utf-8', errors='replace').rstrip()
        gbk = lines[i].decode('gbk', errors='replace').rstrip()
        out.append(f'{i+1}:')
        out.append(f'  UTF8: {utf8[:120]}')
        out.append(f'  GBK:  {gbk[:120]}')

with open(r'E:\DjangoProjects\helloworld\helloworld\_encoding_out.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
