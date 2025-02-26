
from django.contrib import admin

from django.urls import path
from django.conf.urls import include
from django.conf import settings
from django.conf.urls.static import static
from web.urls import urls_reg
from django.views.generic import RedirectView

urlpatterns = [
    path('favicon.ico', RedirectView.as_view(url=settings.STATIC_URL + 'favicon.ico', permanent=True)),
    path('admin/', admin.site.urls),
    path('auth/', include(urls_reg)),
    path('', include('web.urls')), # Маршрутизація для веб-версії
    path('api/', include('api.urls', namespace='api')), # Маршрутизація для REST API

    path('oauth/', include('social_django.urls', namespace='social')) # Аутентифікація через Google

]

if settings.DEBUG:
    urlpatterns += [path('', include('DjangoGramm.dev_urls'))]
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

