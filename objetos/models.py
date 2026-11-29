from django.db import models
from django.conf import settings
from django.utils import timezone
from django.core.validators import FileExtensionValidator
from uuid import uuid4
from pathlib import Path

def photo_path(instance, filename):
    return f'objetos/{uuid4().hex}{Path(filename).suffix.lower()}'

class Objeto(models.Model):
    class Tipo(models.TextChoices):
        PERDIDO='P','Perdido'
        ENCONTRADO='E','Encontrado'
    class Categoria(models.TextChoices):
        ELETRONICOS='eletronicos','Eletrônicos'
        DOCUMENTOS='documentos','Documentos'
        ACESSORIOS='acessorios','Acessórios'
        VESTUARIO='vestuario','Vestuário'
        CHAVES='chaves','Chaves'
        BOLSAS='bolsas','Bolsas e mochilas'
        OUTROS='outros','Outros'
    nome=models.CharField(max_length=120)
    tipo=models.CharField(max_length=1, choices=Tipo.choices)
    categoria=models.CharField(max_length=20,choices=Categoria.choices)
    local=models.CharField(max_length=150)
    data_ocorrencia=models.DateField(default=timezone.localdate)
    descricao=models.TextField(blank=True,max_length=1500)
    foto=models.ImageField(upload_to=photo_path,blank=True,validators=[FileExtensionValidator(['jpg','jpeg','png','webp'])])
    responsavel=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT,related_name='objetos')
    criado_em=models.DateTimeField(auto_now_add=True)
    atualizado_em=models.DateTimeField(auto_now=True)
    devolvido_em=models.DateTimeField(null=True,blank=True)
    class Meta:
        ordering=['-criado_em']
        verbose_name='objeto'
        verbose_name_plural='objetos'
    def __str__(self): return self.nome
    @property
    def devolvido(self): return self.devolvido_em is not None
