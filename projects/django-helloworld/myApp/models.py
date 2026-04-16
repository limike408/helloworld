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
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'novelId'],
                name='collection_user_novelid_uniq',
            ),
        ]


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
    # 阅读行为与背景（灵感档案扩展）
    reading_age = models.CharField("阅龄", max_length=40, default='', blank=True)
    career_field = models.CharField("职业领域", max_length=120, default='', blank=True)
    weekly_read_hours = models.CharField("平均每周阅读小说时长", max_length=60, default='', blank=True)
    reading_platforms = models.CharField("常用阅读平台", max_length=500, default='', blank=True)
    updated = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        db_table = "user_profile"

    def get_personality_list(self):
        return [x.strip() for x in self.personality.split(',') if x.strip()]

    def get_favorite_types_list(self):
        return [x.strip() for x in self.favorite_types.split(',') if x.strip()]

    def get_authors_list(self):
        return [x.strip() for x in self.authors.split(',') if x.strip()]

    def get_reading_platforms_list(self):
        return [x.strip() for x in self.reading_platforms.split(',') if x.strip()]


class UserFeedbackSurvey(models.Model):
    """个人中心「您的反馈」问卷提交记录"""
    id = models.AutoField(primary_key=True, verbose_name='ID')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='feedback_surveys')
    answers = models.JSONField('问卷答案', default=dict)
    created_at = models.DateTimeField('提交时间', auto_now_add=True)

    class Meta:
        db_table = 'user_feedback_survey'
        ordering = ['-created_at']


class CommunityPost(models.Model):
    """交流社区帖子（含转发：repost_of 指向原帖）"""
    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='community_posts')
    content = models.TextField('正文', default='', blank=True)
    image_urls = models.JSONField('配图URL列表', default=list, blank=True)
    is_featured = models.BooleanField('精选', default=False)
    repost_of = models.ForeignKey(
        'self', null=True, blank=True, on_delete=models.CASCADE, related_name='reposts'
    )
    created_at = models.DateTimeField('发布时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)

    class Meta:
        db_table = 'community_post'
        ordering = ['-created_at']


class UserFollow(models.Model):
    """用户关注（follower 关注 following）"""
    id = models.AutoField(primary_key=True)
    follower = models.ForeignKey(User, on_delete=models.CASCADE, related_name='following_rel')
    following = models.ForeignKey(User, on_delete=models.CASCADE, related_name='follower_rel')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'user_follow'
        constraints = [
            models.UniqueConstraint(fields=['follower', 'following'], name='user_follow_uniq'),
        ]


class PostBookmark(models.Model):
    """收藏帖子"""
    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='post_bookmarks')
    post = models.ForeignKey(CommunityPost, on_delete=models.CASCADE, related_name='bookmarks')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'post_bookmark'
        constraints = [
            models.UniqueConstraint(fields=['user', 'post'], name='post_bookmark_user_post_uniq'),
        ]


class CommunityPostView(models.Model):
    """帖子浏览记录（用于「浏览记录」）"""
    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='community_post_views')
    post = models.ForeignKey(CommunityPost, on_delete=models.CASCADE, related_name='view_records')
    last_viewed = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'community_post_view'
        constraints = [
            models.UniqueConstraint(fields=['user', 'post'], name='community_post_view_uniq'),
        ]


class PrivateMessage(models.Model):
    """用户间私信"""
    id = models.AutoField(primary_key=True)
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='pm_sent')
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='pm_received')
    content = models.TextField('内容', default='')
    created_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField('已读时间', null=True, blank=True)

    class Meta:
        db_table = 'private_message'
        ordering = ['created_at']


class CommunityComment(models.Model):
    """帖子评论（parent 非空时为叠楼回复）"""
    id = models.AutoField(primary_key=True)
    post = models.ForeignKey(CommunityPost, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='community_comments')
    parent = models.ForeignKey(
        'self', null=True, blank=True, on_delete=models.CASCADE, related_name='replies'
    )
    content = models.TextField('内容', default='')
    created_at = models.DateTimeField('时间', auto_now_add=True)

    class Meta:
        db_table = 'community_comment'
        ordering = ['created_at']


class PostLike(models.Model):
    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='post_likes')
    post = models.ForeignKey(CommunityPost, on_delete=models.CASCADE, related_name='post_likes')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'post_like'
        constraints = [
            models.UniqueConstraint(fields=['user', 'post'], name='post_like_user_post_uniq'),
        ]


class CommentLike(models.Model):
    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comment_likes')
    comment = models.ForeignKey(CommunityComment, on_delete=models.CASCADE, related_name='comment_likes')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'comment_like'
        constraints = [
            models.UniqueConstraint(fields=['user', 'comment'], name='comment_like_user_comment_uniq'),
        ]