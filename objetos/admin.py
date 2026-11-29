from django.contrib import admin
from .models import Objeto
@admin.register(Objeto)
class ObjetoAdmin(admin.ModelAdmin):
    list_display=('nome','tipo','categoria','local','responsavel','devolvido_em')
    list_filter=('tipo','categoria','devolvido_em')
    search_fields=('nome','local','descricao','responsavel__username')
    readonly_fields=('criado_em','atualizado_em')
admin.site.site_header='AXÔ Business Academic'
admin.site.site_title='AXÔ Academic'
