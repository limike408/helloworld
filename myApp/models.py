from django.db import models

# Create your models here.
from django.db import models

# Create your models here.
class User(models.Model):
    id=models.AutoField("id",primary_key=True)
    username=models.CharField("用户名",max_length=255,default='')
    password = models.CharField("密码", max_length=255, default='')
    avatar = models.CharField("头像", max_length=255, default='/static/assets/img/default-avatar.png')
    createTime = models.DateField("创建时间", auto_now_add=True)
    class Meta:
        db_table="user"

class History(models.Model):
    id=models.AutoField("id",primary_key=True)
    user=models.ForeignKey(User,on_delete=models.CASCADE)
    novelId=models.CharField("小说ID",max_length=255,default='')
    count = models.IntegerField("点击次数", default=1)
    class Meta:
        db_table="history"

class Comment(models.Model):
    id=models.AutoField("id",primary_key=True)
    user=models.ForeignKey(User,on_delete=models.CASCADE)
    page=models.CharField("页面标识",max_length=50,default='')  # firstPage, thirdPage 等
    content=models.TextField("评论内容",default='')
    createTime=models.DateTimeField("创建时间",auto_now_add=True)
    class Meta:
        db_table="comment"