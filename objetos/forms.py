from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.utils import timezone
from .models import Objeto

class CadastroForm(UserCreationForm):
    first_name=forms.CharField(label='Nome',max_length=150)
    email=forms.EmailField(label='E-mail')
    class Meta(UserCreationForm.Meta):
        model=User
        fields=('first_name','username','email','password1','password2')

class ObjetoForm(forms.ModelForm):
    class Meta:
        model=Objeto
        fields=['nome','tipo','categoria','local','data_ocorrencia','descricao','foto']
        widgets={'data_ocorrencia':forms.DateInput(format='%Y-%m-%d',attrs={'type':'date'}),'descricao':forms.Textarea(attrs={'rows':4}),'foto':forms.FileInput(attrs={'accept':'image/jpeg,image/png,image/webp'})}
        labels={'data_ocorrencia':'Data da ocorrência','descricao':'Descrição','foto':'Fotografia (opcional)'}
    def clean_data_ocorrencia(self):
        value=self.cleaned_data['data_ocorrencia']
        if value>timezone.localdate(): raise forms.ValidationError('A data não pode estar no futuro.')
        return value
    def clean_foto(self):
        f=self.cleaned_data.get('foto')
        if 'foto' in self.files and f:
            if f.size>5*1024*1024: raise forms.ValidationError('A imagem deve ter até 5 MB.')
            if f.image.format not in ('JPEG','PNG','WEBP'): raise forms.ValidationError('Use JPG, PNG ou WEBP.')
            if f.image.width*f.image.height>25_000_000: raise forms.ValidationError('Imagem muito grande em pixels.')
        return f
