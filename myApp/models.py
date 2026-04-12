from django.db import models


class User(models.Model):
    id=models.AutoField("id",primary_key=True)
    username=models.CharField("用户名",max_length=255,default='')
    password = models.CharField("密码", max_length=255, default='')
    avatar = models.CharField("头像", max_length=255, default='/static/assets/img/default-avatar.png')
    nickname = models.CharField("昵称", max_length=100, default='', blank=True)
    email = models.EmailField("邮箱", max_length=255, default='', blank=True)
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


class Collection(models.Model):
    """收藏表 - 记录用户收藏的小说"""
    id = models.AutoField("id", primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    novelId = models.CharField("小说ID(详情链接)", max_length=255, default='')
    title = models.CharField("小说标题", max_length=255, default='', blank=True)
    author = models.CharField("作者", max_length=255, default='', blank=True)
    cover = models.CharField("封面URL", max_length=500, default='', blank=True)
    collectTime = models.DateTimeField("收藏时间", auto_now_add=True)

    class Meta:
        db_table = "collection"
        # 同一用户同一小说不能重复收藏
        unique_together = ('user', 'novelId')


class UserProfile(models.Model):
    """用户灵感档案 - 第五页个性化配置"""
    id = models.AutoField("id", primary_key=True)
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    # 基础信息
    gender = models.CharField("性别", max_length=20, default='保密')
    age = models.CharField("年龄范围", max_length=20, default='18-25')
    # 多选标签（用逗号分隔存储）
    personality = models.CharField("性格特点", max_length=255, default='', blank=True)
    hobby = models.CharField("兴趣爱好", max_length=255, default='', blank=True)
    favorite_types = models.CharField("喜欢的小说类型", max_length=255, default='', blank=True)
    writing = models.TextField("写作习惯", default='', blank=True)
    authors = models.CharField("喜欢的作者", max_length=500, default='', blank=True)
    updated = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        db_table = "user_profile"

    def get_personality_list(self):
        return [x.strip() for x in self.personality.split(',') if x.strip()]

    def get_favorite_types_list(self):
        return [x.strip() for x in self.favorite_types.split(',') if x.strip()]

    def get_authors_list(self):
        return [x.strip() for x in self.authors.split(',') if x.strip()]