import django.core.validators
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('resgistration', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='profile',
            name='direccion',
            field=models.CharField(blank=True, default='', max_length=200, verbose_name='Dirección'),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='profile',
            name='telefono',
            field=models.CharField(
                blank=True, default='', max_length=15, verbose_name='Teléfono',
                validators=[django.core.validators.RegexValidator('^\\+?\\d{7,15}$', 'Ingresa un teléfono válido.')],
            ),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='profile',
            name='otp_secret',
            field=models.CharField(blank=True, default='', max_length=32),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='profile',
            name='otp_enabled',
            field=models.BooleanField(default=False),
        ),
    ]
