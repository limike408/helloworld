# -*- coding: utf-8 -*-

with open(r'E:\DjangoProjects\helloworld\helloworld\myApp\templates\collectData.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix the end part
old = '''                    </div>
                  </div>

          </div>

              {% endfor %}



        </div>

        </div>'''

new = '''                    </div>
                  </div>
              </div>
              {% endfor %}
        </div>
        </div>'''

if old in content:
    content = content.replace(old, new)
    with open(r'E:\DjangoProjects\helloworld\helloworld\myApp\templates\collectData.html', 'w', encoding='utf-8') as f:
        f.write(content)
    print('Done')
else:
    print('Not found')