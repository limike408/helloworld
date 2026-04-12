import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'E:\DjangoProjects\helloworld\helloworld\myApp\templates\collectData.html'
with open(path, 'r', encoding='utf-8', errors='ignore') as f:
    content = f.read()

old = '''    <div class="subtitle">
        共收藏 <span class="collect-count">{{ collectList|length }}</span> 本小说 ·
        <span style="opacity:0.7">点击书本 · 翻书阅读详情</span>
    </div>

    {% if collectList %}'''

new = '''    <div class="subtitle">
        共收藏 <span class="collect-count">{{ collectList|length }}</span> 本小说 ·
        <span style="opacity:0.7">点击书本 · 翻书阅读详情</span>
    </div>

    {% if debug_info %}
    <div style="background:rgba(255,200,0,0.1);border:1px solid rgba(255,200,0,0.3);border-radius:8px;padding:12px 20px;margin:10px auto 20px;max-width:700px;text-align:center;color:#fbbf24;font-size:0.82rem;font-family:monospace;word-break:break-all;">
        DEBUG: {{ debug_info }}
    </div>
    {% endif %}

    {% if collectList %}'''

if old in content:
    content = content.replace(old, new)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print('OK: debug div added to template')
else:
    print('NOT FOUND - checking actual content...')
    idx = content.find('subtitle')
    print(repr(content[idx:idx+300]))
