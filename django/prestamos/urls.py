from django.contrib import admin
from django.urls import path, include
# Importa las vistas de autenticación de Django
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('myapp.urls')),
    path('cobranza/', include('cobranza.urls')), # <-- AÑADE ESTA LÍNEA

    # AÑADE ESTAS DOS LÍNEAS PARA EL LOGIN Y LOGOUT
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

]
