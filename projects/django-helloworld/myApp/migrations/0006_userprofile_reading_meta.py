# Generated manually for inspiration archive extended fields

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('myApp', '0005_add_user_profile'),
    ]

    operations = [
        migrations.AddField(
            model_name='userprofile',
            name='reading_age',
            field=models.CharField(blank=True, default='', max_length=40, verbose_name='阅龄'),
        ),
        migrations.AddField(
            model_name='userprofile',
            name='career_field',
            field=models.CharField(blank=True, default='', max_length=120, verbose_name='职业领域'),
        ),
        migrations.AddField(
            model_name='userprofile',
            name='weekly_read_hours',
            field=models.CharField(blank=True, default='', max_length=60, verbose_name='平均每周阅读小说时长'),
        ),
        migrations.AddField(
            model_name='userprofile',
            name='reading_platforms',
            field=models.CharField(blank=True, default='', max_length=500, verbose_name='常用阅读平台'),
        ),
    ]
