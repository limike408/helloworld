# 小说分析系统

## 项目简介
这是一个基于 Django 的小说分析系统，提供小说数据可视化、阅读基因分析、小说发展趋势等功能。

## 功能特性
- 情况概览：展示小说数据的整体情况
- 纵览书海：展示小说数据的详细分析
- 阅读基因：分析用户的阅读偏好和阅读基因
- 小说发展：展示小说发展趋势和变化
- 个人信息：用户个人信息管理

## 技术栈
- Django 4.2.0
- SQLite (生产环境可使用 LAF 云数据库)
- Pandas
- Plotly
- Scikit-learn
- Gunicorn (生产环境)

## 部署指南

### 在 Sealos 上部署
1. 在 Sealos 控制台创建一个 Devbox 实例
2. 将项目文件上传到 Devbox 中
3. 在 Devbox 终端中执行以下命令：
   ```bash
   # 给启动脚本添加执行权限
   chmod +x start.sh
   
   # 运行启动脚本
   ./start.sh
   ```
4. 在 Sealos 应用管理中创建一个新应用，配置如下：
   - 运行环境：选择你的 Devbox
   - 启动命令：`./start.sh`
   - 端口映射：8000 -> 80

### 数据库配置
默认使用 SQLite 数据库，生产环境可配置为 LAF 云数据库：

1. 在 LAF 云开发中创建一个数据库
2. 修改 `config/settings.py` 中的数据库配置：
   ```python
   DATABASES = {
       'default': {
           'ENGINE': 'django.db.backends.mysql',
           'NAME': 'your-database-name',
           'USER': 'your-username',
           'PASSWORD': 'your-password',
           'HOST': 'your-laf-database-host',
           'PORT': '3306',
       }
   }
   ```

### 访问项目
部署完成后，可通过 Sealos 分配的域名访问项目。

## 项目结构
```
helloworld/
├── config/            # 项目配置
├── myApp/             # 主应用
│   ├── templates/     # 模板文件
│   ├── static/        # 静态文件
│   ├── migrations/    # 数据库迁移
│   └── ...
├── requirements.txt   # 依赖文件
├── start.sh           # 启动脚本
└── README.md          # 项目说明
```

## 注意事项
1. 首次部署时会自动创建数据库表结构
2. 静态文件会自动收集到 staticfiles 目录
3. 生产环境建议使用 LAF 云数据库以获得更好的性能
