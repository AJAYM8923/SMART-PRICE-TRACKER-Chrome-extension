from django.urls import path
from .views import TrackProductView

urlpatterns = [
    path('track/', TrackProductView.as_view(), name='track_product'),
]
