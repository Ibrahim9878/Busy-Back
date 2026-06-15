from django.urls import path
from .views import HeadhuntingRequestCreateView

urlpatterns = [
    path("requests/", HeadhuntingRequestCreateView.as_view(), name="headhunting-request"),
]
