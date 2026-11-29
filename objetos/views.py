from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import FileResponse, Http404
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_POST
from .models import Objeto
from .forms import CadastroForm, ObjetoForm

def scope(user):
    qs=Objeto.objects.all()
    return qs if user.is_superuser else qs.filter(responsavel=user)

def home(request):
    return redirect('dashboard') if request.user.is_authenticated else render(request,'home.html')

def signup(request):
    if request.user.is_authenticated: return redirect('dashboard')
    form=CadastroForm(request.POST or None)
    if request.method=='POST' and form.is_valid():
        login(request,form.save())
        return redirect('dashboard')
    return render(request,'registration/signup.html',{'form':form})

@login_required
def dashboard(request):
    qs=scope(request.user)
    n=qs.count(); r=qs.filter(devolvido_em__isnull=False).count()
    return render(request,'objetos/dashboard.html',{'total':n,'devolvidos':r,'abertos':n-r,'taxa':round(100*r/n) if n else 0,'recentes':qs[:5]})

@login_required
def lista(request):
    qs=scope(request.user); q=request.GET.get('q','').strip()[:150]; tipo=request.GET.get('tipo',''); categoria=request.GET.get('categoria',''); status=request.GET.get('status','')
    if q: qs=qs.filter(Q(nome__icontains=q)|Q(descricao__icontains=q)|Q(local__icontains=q))
    if tipo in Objeto.Tipo.values: qs=qs.filter(tipo=tipo)
    if categoria in Objeto.Categoria.values: qs=qs.filter(categoria=categoria)
    if status in ('aberto','devolvido'): qs=qs.filter(devolvido_em__isnull=status=='aberto')
    from django.core.paginator import Paginator
    page=Paginator(qs,12).get_page(request.GET.get('page'))
    return render(request,'objetos/lista.html',{'page_obj':page,'q':q,'tipo':tipo,'categoria':categoria,'status':status,'categorias':Objeto.Categoria.choices})

@login_required
def detalhe(request,pk):
    return render(request,'objetos/detalhe.html',{'objeto':get_object_or_404(scope(request.user),pk=pk)})

@login_required
def criar(request):
    form=ObjetoForm(request.POST or None,request.FILES or None)
    if request.method=='POST' and form.is_valid():
        obj=form.save(commit=False); obj.responsavel=request.user; obj.save()
        messages.success(request,'Objeto registrado com sucesso.'); return redirect('detalhe',pk=obj.pk)
    return render(request,'objetos/form.html',{'form':form,'titulo':'Novo registro'})

@login_required
def editar(request,pk):
    obj=get_object_or_404(scope(request.user),pk=pk)
    if obj.devolvido:
        messages.error(request,'Objetos devolvidos não podem ser editados.'); return redirect('detalhe',pk=pk)
    form=ObjetoForm(request.POST or None,request.FILES or None,instance=obj)
    if request.method=='POST' and form.is_valid():
        form.save(); messages.success(request,'Registro atualizado.'); return redirect('detalhe',pk=pk)
    return render(request,'objetos/form.html',{'form':form,'titulo':'Editar objeto','objeto':obj})

@login_required
def excluir(request,pk):
    obj=get_object_or_404(scope(request.user),pk=pk)
    if request.method=='POST':
        obj.delete(); messages.success(request,'Registro excluído.'); return redirect('lista')
    return render(request,'objetos/excluir.html',{'objeto':obj})

@login_required
@require_POST
def devolver(request,pk):
    obj=get_object_or_404(scope(request.user),pk=pk)
    if request.POST.get('confirmacao') != 'sim':
        messages.error(request,'Confirme a entrega antes de registrar a devolução.')
    elif obj.tipo!=Objeto.Tipo.ENCONTRADO:
        messages.error(request,'Somente objetos encontrados podem ser marcados como devolvidos.')
    else:
        changed=scope(request.user).filter(pk=pk,devolvido_em__isnull=True).update(devolvido_em=timezone.now(),atualizado_em=timezone.now())
        if changed: messages.success(request,'Devolução confirmada.')
    return redirect('detalhe',pk=pk)

@login_required
def foto(request,pk):
    obj=get_object_or_404(scope(request.user),pk=pk)
    if not obj.foto: raise Http404
    try: f=obj.foto.open('rb')
    except FileNotFoundError: raise Http404
    response=FileResponse(f); response['X-Content-Type-Options']='nosniff'; response['Cache-Control']='private, no-store'; return response
