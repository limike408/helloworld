from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('myApp', '0009_community_forum'),
    ]

    operations = [
        migrations.AddField(
            model_name='communitypost',
            name='image_urls',
            field=models.JSONField(blank=True, default=list, verbose_name='配图URL列表'),
        ),
    ]
