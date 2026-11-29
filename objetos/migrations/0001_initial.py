import django.db.models.deletion
import django.core.validators
import django.utils.timezone
import objetos.models
from django.conf import settings
from django.db import migrations, models
class Migration(migrations.Migration):
    initial=True
    dependencies=[migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations=[migrations.CreateModel(name='Objeto',fields=[
        ('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),
        ('nome',models.CharField(max_length=120)),
        ('tipo',models.CharField(choices=[('P','Perdido'),('E','Encontrado')],max_length=1)),
        ('categoria',models.CharField(choices=[('eletronicos','Eletrônicos'),('documentos','Documentos'),('acessorios','Acessórios'),('vestuario','Vestuário'),('chaves','Chaves'),('bolsas','Bolsas e mochilas'),('outros','Outros')],max_length=20)),
        ('local',models.CharField(max_length=150)),
        ('data_ocorrencia',models.DateField(default=django.utils.timezone.localdate)),
        ('descricao',models.TextField(blank=True,max_length=1500)),
        ('foto',models.ImageField(blank=True,upload_to=objetos.models.photo_path,validators=[django.core.validators.FileExtensionValidator(['jpg','jpeg','png','webp'])])),
        ('criado_em',models.DateTimeField(auto_now_add=True)),('atualizado_em',models.DateTimeField(auto_now=True)),('devolvido_em',models.DateTimeField(blank=True,null=True)),
        ('responsavel',models.ForeignKey(on_delete=django.db.models.deletion.PROTECT,related_name='objetos',to=settings.AUTH_USER_MODEL))],options={'ordering':['-criado_em'],'verbose_name':'objeto','verbose_name_plural':'objetos'})]
