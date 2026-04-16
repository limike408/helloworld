# -*- coding: utf-8 -*-
import codecs

with open(r'E:\DjangoProjects\helloworld\helloworld\myApp\templates\collectData.html', 'r', encoding='utf-8') as f:
    content = f.read()

old = '''              {% for i in collectList %}
                  <div class="card" style="width:20rem;"><img class="card-img-top" src="{{ i.cover }}" alt="...">
                    <div class="card-body">
                      <h5 class="card-title">{{ i.title }}</h5>
                        <p class="card-text">
                        <p class="text-info">类型:{{ i.type }}</p>
                        <p class="text-warning">评分：{{ i.rate }}</p>
                        <p class="text-secondary">阅读量:{{ i.allRead }}</p>

                    </p><a href="" class="btn btn-warning">取消收藏</a>
                    </div>
                  </div>

          </div>

              {% endfor %}'''

new = '''              {% for i in collectList %}
              <div class="col-md-3 col-sm-4 col-6 mb-4">
                  <div class="card h-100">
                    <img class="card-img-top" src="{{ i.cover }}" alt="..." style="height: 200px; object-fit: cover;">
                    <div class="card-body">
                      <h5 class="card-title">{{ i.title }}</h5>
                      <p class="text-info">类型: {{ i.type }}</p>
                      <p class="text-warning">评分: {{ i.rate }}</p>
                      <p class="text-secondary">阅读量: {{ i.allRead }}</p>
                      <a href="" class="btn btn-warning btn-sm">取消收藏</a>
                    </div>
                  </div>
              </div>
              {% endfor %}'''

if old in content:
    content = content.replace(old, new)
    with open(r'E:\DjangoProjects\helloworld\helloworld\myApp\templates\collectData.html', 'w', encoding='utf-8') as f:
        f.write(content)
    print('Done')
else:
    print('Not found, trying simpler approach')
    # Try simpler approach - just replace the row div
    old2 = '''        <div class="row">

              {% for i in collectList %}
                  <div class="card" style="width:20rem;"><img class="card-img-top" src="{{ i.cover }}" alt="...">'''
    new2 = '''        <div class="row">
              {% for i in collectList %}
              <div class="col-md-3 col-sm-4 col-6 mb-4">
                  <div class="card h-100">
                    <img class="card-img-top" src="{{ i.cover }}" alt="..." style="height: 200px; object-fit: cover;">'''
    
    if old2 in content:
        content = content.replace(old2, new2)
        with open(r'E:\DjangoProjects\helloworld\helloworld\myApp\templates\collectData.html', 'w', encoding='utf-8') as f:
            f.write(content)
        print('Done with simpler approach')