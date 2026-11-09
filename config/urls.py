"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from tickets import views

urlpatterns = [
    path('admin/', admin.site.urls),

    path('', views.inicio, name='inicio'),
    path('mis-incidencias/', views.mis_incidencias, name='mis_incidencias'),

    path('registrar-ticket/', views.registrar_ticket, name='registrar_ticket'),

path(
    'cambiar-estado/<int:id>/',
    views.cambiar_estado,
    name='cambiar_estado'
),
path('usuarios/', views.usuarios, name='usuarios'),
path(
    'cambiar-estado-usuario/<int:id>/',
    views.cambiar_estado_usuario,
    name='cambiar_estado_usuario'
),

path(
    'actualizar-estado-tecnico/<int:id>/',
    views.actualizar_estado_tecnico,
    name='actualizar_estado_tecnico'
),
path(
    'mis-tickets-asignados/',
    views.mis_tickets_asignados,
    name='mis_tickets_asignados'
),
path(
    'editar-usuario/<int:id>/',
    views.editar_usuario,
    name='editar_usuario'
),

path(
    'registrar-usuario/',
    views.registrar_usuario,
    name='registrar_usuario'
),

path(
    'detalle-ticket-tecnico/<int:id>/',
    views.detalle_ticket_tecnico,
    name='detalle_ticket_tecnico'
),

path(
    'asignar-tecnico/<int:id>/',
    views.asignar_tecnico,
    name='asignar_tecnico'
),

    path(
    'todas-incidencias/',
    views.todas_incidencias,
    name='todas_incidencias'
),

    path(
        'login/',
        auth_views.LoginView.as_view(),
        name='login'
    ),

    path(
        'logout/',
        auth_views.LogoutView.as_view(),
        name='logout'
    ),
]