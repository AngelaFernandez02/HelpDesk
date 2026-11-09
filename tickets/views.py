

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.views.decorators.http import require_POST
from .forms import (
    TicketForm,
    AsignarTecnicoForm,
    RegistroUsuarioForm,
    EditarUsuarioForm
)
from django.db.models import Q

from .models import Ticket


from django.contrib.auth.decorators import login_required, user_passes_test

def es_administrador(user):
    return user.is_superuser or user.groups.filter(
        name='Administrador'
    ).exists()


@login_required
@user_passes_test(es_administrador)
def todas_incidencias(request):

    incidencias = Ticket.objects.select_related(
        'categoria',
        'creado_por',
        'asignado_a'
    ).all()

    # Obtener los filtros
    busqueda = request.GET.get('buscar', '')
    estado = request.GET.get('estado', '')
    prioridad = request.GET.get('prioridad', '')

    # Buscar por título, descripción o usuario
    if busqueda:
        incidencias = incidencias.filter(
            Q(titulo__icontains=busqueda) |
            Q(descripcion__icontains=busqueda) |
            Q(creado_por__username__icontains=busqueda)
        )

    # Filtrar por estado
    if estado:
        incidencias = incidencias.filter(estado=estado)

    # Filtrar por prioridad
    if prioridad:
        incidencias = incidencias.filter(prioridad=prioridad)

    incidencias = incidencias.order_by('-fecha_creacion')

    return render(request, 'tickets/todas_incidencias.html', {
        'incidencias': incidencias,
        'busqueda': busqueda,
        'estado_seleccionado': estado,
        'prioridad_seleccionada': prioridad,
    })



@login_required
def inicio(request):

    tickets_abiertos = Ticket.objects.filter(
        estado='ABIERTO'
    ).count()

    tickets_proceso = Ticket.objects.filter(
        estado='EN_PROCESO'
    ).count()

    tickets_resueltos = Ticket.objects.filter(
        estado='RESUELTO'
    ).count()

    tickets_recientes = Ticket.objects.select_related(
        'categoria',
        'creado_por'
    ).order_by('-fecha_creacion')[:5]

    contexto = {
        'tickets_abiertos': tickets_abiertos,
        'tickets_proceso': tickets_proceso,
        'tickets_resueltos': tickets_resueltos,
        'tickets_recientes': tickets_recientes
    }

    return render(request, 'tickets/inicio.html', contexto)


@login_required
def registrar_ticket(request):

    if request.method == 'POST':
        formulario = TicketForm(request.POST)

        if formulario.is_valid():
            ticket = formulario.save(commit=False)
            ticket.creado_por = request.user
            ticket.save()

            messages.success(
                request,
                'La incidencia se registró correctamente.'
            )

            return redirect('inicio')

    else:
        formulario = TicketForm()

    return render(
        request,
        'tickets/registrar_ticket.html',
        {'formulario': formulario}
    )


@login_required
def mis_incidencias(request):

    incidencias = Ticket.objects.filter(
        creado_por=request.user
    ).select_related(
        'categoria'
    ).order_by('-fecha_creacion')

    contexto = {
        'incidencias': incidencias
    }

    return render(
        request,
        'tickets/mis_incidencias.html',
        contexto
    )



@login_required
@user_passes_test(es_administrador)
def cambiar_estado(request, id):

    incidencia = get_object_or_404(Ticket, id=id)

    if request.method == 'POST':

        nuevo_estado = request.POST.get('estado')

        estados_validos = [
            'ABIERTO',
            'EN_PROCESO',
            'RESUELTO',
            'CERRADO'
        ]

        if nuevo_estado in estados_validos:
            incidencia.estado = nuevo_estado
            incidencia.save()

            messages.success(
                request,
                'El estado de la incidencia se actualizó correctamente.'
            )

        else:
            messages.error(
                request,
                'El estado seleccionado no es válido.'
            )

    return redirect('todas_incidencias')

@login_required
@user_passes_test(es_administrador)
def asignar_tecnico(request, id):

    ticket = get_object_or_404(Ticket, id=id)

    if request.method == 'POST':
        formulario = AsignarTecnicoForm(request.POST)

        if formulario.is_valid():
            ticket.asignado_a = formulario.cleaned_data['tecnico']
            ticket.save()

            messages.success(
                request,
                'El técnico fue asignado correctamente.'
            )

            return redirect('todas_incidencias')

    else:
        formulario = AsignarTecnicoForm()

    return render(request, 'tickets/asignar_tecnico.html', {
        'formulario': formulario,
        'ticket': ticket
    })


@login_required
@user_passes_test(es_administrador)
def registrar_usuario(request):

    if request.method == 'POST':
        formulario = RegistroUsuarioForm(request.POST)

        if formulario.is_valid():
            formulario.save()

            messages.success(
                request,
                'El usuario fue registrado correctamente.'
            )

            return redirect('usuarios')

    else:
        formulario = RegistroUsuarioForm()

    return render(request, 'tickets/registrar_usuario.html', {
        'formulario': formulario
    })


@login_required
@user_passes_test(es_administrador)
def usuarios(request):

    Usuario = get_user_model()

    lista_usuarios = Usuario.objects.prefetch_related(
        'groups'
    ).order_by('username')

    return render(request, 'tickets/usuarios.html', {
        'usuarios': lista_usuarios
    })


@login_required
@user_passes_test(es_administrador)
@require_POST
def cambiar_estado_usuario(request, id):

    Usuario = get_user_model()

    usuario = get_object_or_404(Usuario, id=id)

    # Evitar desactivar la propia cuenta
    if usuario.id == request.user.id:
        messages.error(
            request,
            'No puedes cambiar el estado de tu propia cuenta.'
        )
        return redirect('usuarios')

    # Evitar modificar cuentas de superusuario
    if usuario.is_superuser:
        messages.error(
            request,
            'No puedes modificar una cuenta de superusuario.'
        )
        return redirect('usuarios')

    usuario.is_active = not usuario.is_active
    usuario.save()

    if usuario.is_active:
        messages.success(request, 'Usuario activado correctamente.')
    else:
        messages.success(request, 'Usuario desactivado correctamente.')

    return redirect('usuarios')


@login_required
@user_passes_test(es_administrador)
def editar_usuario(request, id):

    Usuario = get_user_model()
    usuario = get_object_or_404(Usuario, id=id)

    # Evitar modificar cuentas de superusuario
    if usuario.is_superuser:
        messages.error(request, 'No puedes modificar una cuenta de superusuario.')
        return redirect('usuarios')

    if request.method == 'POST':
        formulario = EditarUsuarioForm(request.POST, instance=usuario)

        if formulario.is_valid():
            formulario.save()

            messages.success(
                request,
                'El usuario se actualizó correctamente.'
            )

            return redirect('usuarios')

    else:
        formulario = EditarUsuarioForm(instance=usuario)

    return render(
        request,
        'tickets/editar_usuario.html',
        {'formulario': formulario, 'usuario': usuario}
    )


@login_required
def mis_tickets_asignados(request):

    incidencias = Ticket.objects.filter(
        asignado_a=request.user
    ).order_by('-fecha_creacion')

    return render(
        request,
        'tickets/mis_tickets_asignados.html',
        {'incidencias': incidencias}
    )


@login_required
@require_POST
def actualizar_estado_tecnico(request, id):

    ticket = get_object_or_404(
        Ticket,
        id=id,
        asignado_a=request.user
    )

    nuevo_estado = request.POST.get('estado')

    estados_permitidos = [
        'EN_PROCESO',
        'RESUELTO'
    ]

    if nuevo_estado in estados_permitidos:
        ticket.estado = nuevo_estado
        ticket.save()

        messages.success(
            request,
            'El estado de la incidencia se actualizó correctamente.'
        )
    else:
        messages.error(
            request,
            'El estado seleccionado no es válido.'
        )

    return redirect('mis_tickets_asignados')


@login_required
@require_POST
def actualizar_estado_tecnico(request, id):

    ticket = get_object_or_404(
        Ticket,
        id=id,
        asignado_a=request.user
    )

    if ticket.estado == 'RESUELTO':
        messages.error(
            request,
            'Esta incidencia ya está resuelta y no puede modificarse.'
        )
        return redirect('mis_tickets_asignados')

    nuevo_estado = request.POST.get('estado')

    estados_permitidos = ['EN_PROCESO', 'RESUELTO']

    if nuevo_estado in estados_permitidos:
        ticket.estado = nuevo_estado
        ticket.save()

        messages.success(
            request,
            'El estado de la incidencia se actualizó correctamente.'
        )
    else:
        messages.error(
            request,
            'El estado seleccionado no es válido.'
        )

    return redirect('mis_tickets_asignados')
@login_required
def detalle_ticket_tecnico(request, id):

    ticket = get_object_or_404(
        Ticket,
        id=id,
        asignado_a=request.user
    )

    return render(
        request,
        'tickets/detalle_ticket_tecnico.html',
        {'ticket': ticket}
    )