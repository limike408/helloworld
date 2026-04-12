import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'E:\DjangoProjects\helloworld\helloworld\myApp\templates\collectData.html'
with open(path, encoding='utf-8') as f:
    c = f.read()

# Find the subtitle div and add a small debug below it
old = '    <div class="subtitle">\n        共收藏 <span class="collect-count">{{ collectList|length }}</span> 本小说 ·\n        <span style="opacity:0.7">点击书本 · 翻书阅读详情</span>\n    </div>\n\n</div>'

new = '    <div class="subtitle">\n        共收藏 <span class="collect-count">{{ collectList|length }}</span> 本小说 ·\n        <span style="opacity:0.7">点击书本 · 翻书阅读详情</span>\n    </div>\n\n    {% if not userInfo %}\n    <div style="text-align:center;margin:12px 0;color:#94a3b8;font-size:0.85rem;">\n        未登录 · <a href="/myApp/login/" style="color:#8EE6E6;">点击登录</a>\n    </div>\n    {% endif %}\n\n</div>'

if old in c:
    c = c.replace(old, new)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(c)
    print('OK: mini debug added')
else:
    print('NOT FOUND')
    idx = c.find('class="subtitle"')
    print(repr(c[idx:idx+200]))
