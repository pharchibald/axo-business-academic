from io import BytesIO
from tempfile import TemporaryDirectory
from PIL import Image
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, Client, override_settings
from django.urls import reverse
from django.utils import timezone
from .models import Objeto

class FluxoAcademicoTests(TestCase):
    def setUp(self):
        User=get_user_model()
        self.user=User.objects.create_user(username='aluno',password='Senha-Teste-42!')
        self.other=User.objects.create_user(username='outro',password='Senha-Teste-42!')
        self.client.force_login(self.user)
        self.data={'nome':'Carteira preta','tipo':'E','categoria':'acessorios','local':'Biblioteca','data_ocorrencia':timezone.localdate().isoformat(),'descricao':'Registro fictício'}
    def test_paginas_publicas_e_login(self):
        self.client.logout()
        for route in ('home','login','signup'):
            self.assertEqual(self.client.get(reverse(route)).status_code,200)
        self.assertEqual(self.client.get(reverse('dashboard')).status_code,302)
        self.assertTrue(self.client.login(username='aluno',password='Senha-Teste-42!'))
    def test_cadastro_conta(self):
        self.client.logout()
        r=self.client.post(reverse('signup'),{'username':'novo','first_name':'Teste','email':'teste@example.com','password1':'UmaSenha-Forte!97','password2':'UmaSenha-Forte!97'})
        self.assertRedirects(r,reverse('dashboard'))
        self.assertTrue(get_user_model().objects.filter(username='novo').exists())
    def test_crud_devolucao_dashboard(self):
        r=self.client.post(reverse('criar'),self.data)
        obj=Objeto.objects.get(responsavel=self.user)
        self.assertRedirects(r,reverse('detalhe',args=[obj.pk]))
        self.assertContains(self.client.get(reverse('lista')+'?q=Carteira'),'Carteira preta')
        self.assertNotContains(self.client.get(reverse('lista')+'?q=Celular'),'Carteira preta')
        self.assertEqual(self.client.post(reverse('editar',args=[obj.pk]),dict(self.data,nome='Carteira azul')).status_code,302)
        obj.refresh_from_db(); self.assertEqual(obj.nome,'Carteira azul')
        self.assertEqual(self.client.get(reverse('devolver',args=[obj.pk])).status_code,405)
        self.client.post(reverse('devolver',args=[obj.pk]),{'confirmacao':'sim'})
        obj.refresh_from_db(); self.assertTrue(obj.devolvido)
        self.assertEqual(self.client.get(reverse('dashboard')).context['taxa'],100)
        self.client.get(reverse('excluir',args=[obj.pk])); self.assertTrue(Objeto.objects.filter(pk=obj.pk).exists())
        self.client.post(reverse('excluir',args=[obj.pk])); self.assertFalse(Objeto.objects.filter(pk=obj.pk).exists())
    def test_isolamento(self):
        obj=Objeto.objects.create(**self.data,responsavel=self.other)
        self.assertNotContains(self.client.get(reverse('lista')),obj.nome)
        for route in ('detalhe','editar','excluir','foto'):
            self.assertEqual(self.client.get(reverse(route,args=[obj.pk])).status_code,404)
        for route in ('editar','excluir','devolver'):
            self.assertEqual(self.client.post(reverse(route,args=[obj.pk]),self.data).status_code,404)
        self.assertTrue(Objeto.objects.filter(pk=obj.pk).exists())
    def test_foto_privada(self):
        with TemporaryDirectory() as tmp, override_settings(MEDIA_ROOT=tmp):
            buf=BytesIO(); Image.new('RGB',(20,20),'blue').save(buf,format='PNG')
            self.client.post(reverse('criar'),dict(self.data,foto=SimpleUploadedFile('teste.png',buf.getvalue(),content_type='image/png')))
            obj=Objeto.objects.get(responsavel=self.user)
            response=self.client.get(reverse('foto',args=[obj.pk])); self.assertEqual(response.status_code,200); response.close()
            self.client.force_login(self.other)
            self.assertEqual(self.client.get(reverse('foto',args=[obj.pk])).status_code,404)
    def test_csrf(self):
        client=Client(enforce_csrf_checks=True); client.force_login(self.user)
        self.assertEqual(client.post(reverse('criar'),self.data).status_code,403)
