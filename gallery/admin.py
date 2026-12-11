from django.contrib import admin

from .models import Item


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ("name", "brand", "year", "owner", "is_published", "created_at")
    list_filter = ("is_published", "brand", "year")
    search_fields = ("name", "brand", "description", "owner__username")
    list_select_related = ("owner",)
    readonly_fields = ("created_at", "updated_at")
