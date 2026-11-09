from django.contrib import admin

# Register your models here.

from .models import Categoria, Ticket


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'activa', 'fecha_creacion')
    search_fields = ('nombre',)


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'titulo',
        'categoria',
        'prioridad',
        'estado',
        'creado_por',
        'asignado_a'
    )

    list_filter = ('estado', 'prioridad', 'categoria')

    search_fields = ('titulo', 'descripcion')
