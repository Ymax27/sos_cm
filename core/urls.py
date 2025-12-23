"""
URL configuration for core project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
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
from django.urls import path, include

from django.conf import settings
from django.conf.urls.static import static
from alerts.views import home, detail_disparition, envoyer_indice, like_disparition, creer_signalement, page_paiement, SignUpView, mes_signalements, marquer_retrouve # Importez la nouvelle vue

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home, name='home'), # La page d'accueil
    path('signup/', SignUpView.as_view(), name='signup'),
    path('accounts/', include('django.contrib.auth.urls')),
    path('disparition/<int:pk>/', detail_disparition, name='detail_disparition'),
    path('signaler/', creer_signalement, name='creer_signalement'),
    path('paiement/<int:pk>/', page_paiement, name='page_paiement'),
    path('accounts/', include('django.contrib.auth.urls')),
    path('mes-signalements/', mes_signalements, name='mes_signalements'),
    path('marquer-retrouve/<int:pk>/', marquer_retrouve, name='marquer_retrouve'),
    path('like/<int:pk>/', like_disparition, name='like_disparition'),
    path('envoyer-indice/<int:pk>/', envoyer_indice, name='envoyer_indice'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
