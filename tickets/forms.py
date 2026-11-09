
from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import Group

from .models import Ticket

Usuario = get_user_model()


# FORMULARIO PARA REGISTRAR TICKETS
class TicketForm(forms.ModelForm):

    class Meta:
        model = Ticket

        fields = [
            'titulo',
            'descripcion',
            'categoria',
            'prioridad'
        ]

        widgets = {
            'titulo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ej. Mi computadora no enciende'
            }),

            'descripcion': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Describe el problema...',
                'rows': 4
            }),

            'categoria': forms.Select(attrs={
                'class': 'form-select'
            }),

            'prioridad': forms.Select(attrs={
                'class': 'form-select'
            })
        }


# FORMULARIO PARA ASIGNAR TÉCNICOS
class AsignarTecnicoForm(forms.Form):

    tecnico = forms.ModelChoiceField(
        queryset=Usuario.objects.filter(
            groups__name='Tecnico',
            is_active=True
        ).distinct(),
        empty_label="Selecciona un técnico",
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )


# FORMULARIO PARA REGISTRAR USUARIOS
class RegistroUsuarioForm(UserCreationForm):

    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control'
        })
    )

    first_name = forms.CharField(
        label='Nombre',
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control'
        })
    )

    last_name = forms.CharField(
        label='Apellidos',
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control'
        })
    )

    grupo = forms.ModelChoiceField(
        queryset=Group.objects.filter(
            name__in=['Administrador', 'Usuario', 'Tecnico']
        ),
        label='Rol del usuario',
        empty_label='Selecciona un rol',
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )

    class Meta:
        model = Usuario
        fields = [
            'username',
            'first_name',
            'last_name',
            'email',
            'grupo',
            'password1',
            'password2'
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for campo in self.fields.values():
            campo.widget.attrs.update({
                'class': 'form-control'
            })

        self.fields['grupo'].widget.attrs.update({
            'class': 'form-select'
        })

    def save(self, commit=True):
        usuario = super().save(commit=False)

        usuario.email = self.cleaned_data['email']
        usuario.first_name = self.cleaned_data['first_name']
        usuario.last_name = self.cleaned_data['last_name']

        if commit:
            usuario.save()
            usuario.groups.add(self.cleaned_data['grupo'])

        return usuario
    

    # FORMULARIO PARA EDITAR USUARIOS
class EditarUsuarioForm(forms.ModelForm):

    grupo = forms.ModelChoiceField(
        queryset=Group.objects.filter(
            name__in=['Administrador', 'Usuario', 'Tecnico']
        ),
        label='Rol del usuario',
        empty_label='Selecciona un rol',
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    class Meta:
        model = Usuario
        fields = ['username', 'first_name', 'last_name', 'email']

        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        grupo_actual = self.instance.groups.first()

        if grupo_actual:
            self.fields['grupo'].initial = grupo_actual

    def save(self, commit=True):
        usuario = super().save(commit=commit)

        if commit:
            usuario.groups.clear()
            usuario.groups.add(self.cleaned_data['grupo'])

        return usuario
