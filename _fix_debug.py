import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'E:\DjangoProjects\helloworld\helloworld\myApp\templates\collectData.html'
with open(path, encoding='utf-8') as f:
    c = f.read()

# Remove debug div block
search = "    {% if debug_info %}"
if search in c:
    # Find the full block and remove it
    idx = c.find(search)
    end = c.find('    {% endif %}', idx)
    end = c.find('    {% endif %}', end + 10)
    # remove from before {% if debug_info %} to after {% endif %}
    block_start = c.rfind('\n', 0, idx)
    block_end = c.find('\n', end + 10)
    c = c[:block_start] + c[block_end:]
    with open(path, 'w', encoding='utf-8') as f:
        f.write(c)
    print('OK: debug removed from template')
else:
    print('debug block not found, checking for debug_info in c...')
    idx = c.find('debug_info')
    if idx >= 0:
        print(repr(c[max(0,idx-100):idx+200]))
    else:
        print('no debug_info anywhere')
