import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('myApp', '0010_community_post_images'),
    ]

    operations = [
        migrations.AddField(
            model_name='communitypost',
            name='is_featured',
            field=models.BooleanField(default=False, verbose_name='精选'),
        ),
        migrations.CreateModel(
            name='UserFollow',
            fields=[
                ('id', models.AutoField(primary_key=True, serialize=False)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('follower', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='following_rel', to='myApp.user',
                )),
                ('following', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='follower_rel', to='myApp.user',
                )),
            ],
            options={'db_table': 'user_follow'},
        ),
        migrations.AddConstraint(
            model_name='userfollow',
            constraint=models.UniqueConstraint(fields=('follower', 'following'), name='user_follow_uniq'),
        ),
        migrations.CreateModel(
            name='PostBookmark',
            fields=[
                ('id', models.AutoField(primary_key=True, serialize=False)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('post', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='bookmarks', to='myApp.communitypost',
                )),
                ('user', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='post_bookmarks', to='myApp.user',
                )),
            ],
            options={'db_table': 'post_bookmark'},
        ),
        migrations.AddConstraint(
            model_name='postbookmark',
            constraint=models.UniqueConstraint(fields=('user', 'post'), name='post_bookmark_user_post_uniq'),
        ),
        migrations.CreateModel(
            name='CommunityPostView',
            fields=[
                ('id', models.AutoField(primary_key=True, serialize=False)),
                ('last_viewed', models.DateTimeField(auto_now=True)),
                ('post', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='view_records', to='myApp.communitypost',
                )),
                ('user', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='community_post_views', to='myApp.user',
                )),
            ],
            options={'db_table': 'community_post_view'},
        ),
        migrations.AddConstraint(
            model_name='communitypostview',
            constraint=models.UniqueConstraint(fields=('user', 'post'), name='community_post_view_uniq'),
        ),
        migrations.CreateModel(
            name='PrivateMessage',
            fields=[
                ('id', models.AutoField(primary_key=True, serialize=False)),
                ('content', models.TextField(default='', verbose_name='内容')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('read_at', models.DateTimeField(blank=True, null=True, verbose_name='已读时间')),
                ('receiver', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='pm_received', to='myApp.user',
                )),
                ('sender', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='pm_sent', to='myApp.user',
                )),
            ],
            options={
                'db_table': 'private_message',
                'ordering': ['created_at'],
            },
        ),
    ]
