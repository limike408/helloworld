# User feedback questionnaire (个人中心「您的反馈」)

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('myApp', '0006_userprofile_reading_meta'),
    ]

    operations = [
        migrations.CreateModel(
            name='UserFeedbackSurvey',
            fields=[
                ('id', models.AutoField(primary_key=True, serialize=False, verbose_name='ID')),
                ('answers', models.JSONField(default=dict, verbose_name='问卷答案')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='提交时间')),
                ('user', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='feedback_surveys',
                    to='myApp.user',
                )),
            ],
            options={
                'db_table': 'user_feedback_survey',
                'ordering': ['-created_at'],
            },
        ),
    ]
