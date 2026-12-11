from django.urls import path

from . import views

app_name = "gallery"

urlpatterns = [
    path("", views.ItemListView.as_view(), name="list"),
    path("items/<int:pk>/", views.ItemDetailView.as_view(), name="detail"),
    path("items/new/", views.ItemCreateView.as_view(), name="create"),
    path("items/<int:pk>/edit/", views.ItemUpdateView.as_view(), name="update"),
    path("items/<int:pk>/delete/", views.ItemDeleteView.as_view(), name="delete"),
    path("my-items/", views.MyItemListView.as_view(), name="my-items"),
]
