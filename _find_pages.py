import sys, re
sys.stdout.reconfigure(encoding='utf-8')

with open(r'E:\DjangoProjects\helloworld\helloworld\myApp\templates\lead.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Find the pages array
m = re.search(r'const pages\s*=\s*\[', content)
if m:
    start = m.start()
    # Find the matching closing bracket
    bracket_count = 0
    end = start
    for i in range(m.end() - 1, len(content)):
        if content[i] == '[':
            bracket_count += 1
        elif content[i] == ']':
            bracket_count -= 1
            if bracket_count == 0:
                end = i + 1
                break
    print("=== pages array ===")
    print(content[start:end])
else:
    print("pages array not found")
