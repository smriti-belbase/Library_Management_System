from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('books', '0004_borrowrecord_fine_amount'),
    ]

    operations = [
        migrations.AddField(
            model_name='borrowrecord',
            name='fine_paid',
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name='borrowrecord',
            name='extension_requested',
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name='borrowrecord',
            name='return_requested',
            field=models.BooleanField(default=False),
        ),
    ]


