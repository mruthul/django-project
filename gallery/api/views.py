from django.db.models import Q
from rest_framework import permissions, viewsets
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser

from ..models import Item
from .permissions import IsOwnerOrReadOnly
from .serializers import ItemSerializer


class ItemViewSet(viewsets.ModelViewSet):
    """CRUD API for gallery items.

    Anonymous users see published items. Signed-in users also see their own
    unpublished items and may create, update and delete only their own items.
    """

    serializer_class = ItemSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    filterset_fields = ["brand", "year"]
    search_fields = ["name", "brand", "description"]
    ordering_fields = ["created_at", "year", "name"]

    def get_queryset(self):
        qs = Item.objects.select_related("owner")
        user = self.request.user
        if user.is_authenticated:
            return qs.filter(Q(is_published=True) | Q(owner=user))
        return qs.filter(is_published=True)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    def perform_destroy(self, instance):
        instance.image.delete(save=False)
        instance.delete()
