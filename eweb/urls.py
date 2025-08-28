from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('therapist/', include('therapist.urls')),
    path('real_state/', include('real_state.urls')),
]
