# Django 6：将 collection 的 unique_together 转为 UniqueConstraint（与 models.Meta.constraints 一致）

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('myApp', '0007_user_feedback_survey'),
    ]

    operations = [
        migrations.AlterUniqueTogether(
            name='collection',
            unique_together=set(),
        ),
        migrations.AddConstraint(
            model_name='collection',
            constraint=models.UniqueConstraint(
                fields=('user', 'novelId'),
                name='collection_user_novelid_uniq',
            ),
        ),
    ]
