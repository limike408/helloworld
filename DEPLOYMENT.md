# PythonAnywhere 部署指南

## 前期准备

1. 注册 PythonAnywhere 账号：https://www.pythonanywhere.com
2. 准备好你的 GitHub/GitLab 仓库（可选，但推荐）

## 部署步骤

### 第一步：上传代码到 PythonAnywhere

#### 方法一：使用 Git（推荐）
1. 在 PythonAnywhere 控制台中运行：
   ```bash
   cd ~
   git clone <你的仓库地址>
   cd helloworld
   ```

#### 方法二：使用文件上传
1. 进入 PythonAnywhere 的 "Files" 页面
2. 创建 `helloworld` 目录
3. 上传所有项目文件（除了 `.venv` 和其他本地配置）

### 第二步：创建虚拟环境

1. 在 PythonAnywhere 控制台中：
   ```bash
   cd ~/helloworld
   mkvirtualenv --python=/usr/bin/python3.11 myvenv
   workon myvenv
   pip install -r requirements.txt
   ```

### 第三步：配置数据库

PythonAnywhere 提供 MySQL 数据库，你需要：

1. 在 PythonAnywhere 控制面板创建 MySQL 数据库
2. 修改 `config/settings.py` 中的数据库配置：
   ```python
   DATABASES = {
       'default': {
           'ENGINE': 'django.db.backends.mysql',
           'NAME': '<你的用户名>$novelData',
           'USER': '<你的用户名>',
           'PASSWORD': '<你的数据库密码>',
           'HOST': '<你的用户名>.mysql.pythonanywhere-services.com',
           'PORT': '3306',
       }
   }
   ```

### 第四步：收集静态文件

```bash
cd ~/helloworld
workon myvenv
python manage.py collectstatic
```

### 第五步：配置 WSGI 文件

1. 在 PythonAnywhere 控制面板进入 "Web" 页面
2. 点击 "Add a new web app"
3. 选择 "Manual configuration"
4. 选择 Python 3.11
5. 在 WSGI 配置文件中，替换内容为：

```python
import os
import sys

path = '/home/<你的用户名>/helloworld'
if path not in sys.path:
    sys.path.append(path)

os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```

### 第六步：配置静态文件

在 Web 页面的 "Static files" 部分添加：

- URL: `/static/`
- Directory: `/home/<你的用户名>/helloworld/static`

### 第七步：运行数据库迁移

```bash
cd ~/helloworld
workon myvenv
python manage.py migrate
```

### 第八步：创建超级用户（可选）

```bash
python manage.py createsuperuser
```

### 第九步：重启 Web 应用

在 PythonAnywhere 的 Web 页面点击 "Reload" 按钮

## 重要配置提醒

### 生产环境安全配置

在 `config/settings.py` 中：
- 设置 `DEBUG = False`
- 配置 `ALLOWED_HOSTS = ['<你的用户名>.pythonanywhere.com']`
- 使用环境变量存储 `SECRET_KEY`

### 免费套餐限制

- 每天需要访问一次以保持活跃
- 带宽和存储有限制
- 数据库容量有限

## 常见问题

1. **静态文件不显示？** 确保运行了 `collectstatic` 并正确配置了静态文件路径
2. **数据库连接失败？** 检查数据库配置中的用户名和主机名
3. **应用无法加载？** 检查虚拟环境是否正确激活，依赖是否安装完整
