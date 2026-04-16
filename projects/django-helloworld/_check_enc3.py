with open(r'E:\DjangoProjects\helloworld\helloworld\myApp\templates\collectData.html', 'rb') as f:
    raw = f.read()

# Search for the garbled patterns
import re

# Find all non-ASCII content
out = []
for m in re.finditer(rb'[^\x00-\x7f\n\r\t <>/="\'a-zA-Z0-9._\-:,;{}()\[\]#@!?$%^&*+~`|\\]', raw):
    pos = m.start()
    # Get surrounding context
    start = max(0, pos - 30)
    end = min(len(raw), pos + 30)
    context = raw[start:end]
    out.append(f'Offset {pos}: hex={raw[pos]:02x} context={context}')

with open(r'E:\DjangoProjects\helloworld\helloworld\_enc_out2.txt', 'w', encoding='utf-8') as f:
    # Just decode and check the key areas
    try:
        text = raw.decode('utf-8')
        f.write('File is valid UTF-8\n')
    except Exception as e:
        f.write(f'File is NOT valid UTF-8: {e}\n')
    
    # Find lines with text-info, text-warning, text-secondary
    for pattern in [b'text-info', b'text-warning', b'text-secondary']:
        positions = [m.start() for m in re.finditer(pattern, raw)]
        for pos in positions:
            start = max(0, pos - 10)
            end = min(len(raw), pos + 120)
            try:
                line = raw[start:end].decode('utf-8', errors='replace')
            except:
                line = repr(raw[start:end])
            f.write(f'{pattern.decode()} at {pos}: {line}\n\n')
