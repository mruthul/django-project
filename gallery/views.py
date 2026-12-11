from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Q
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import ItemFilterForm, ItemForm
from .models import Item


class ItemListView(ListView):
    """Public gallery with search, brand/year filters and pagination."""

    template_name = "gallery/item_list.html"
    context_object_name = "items"
    paginate_by = 12

    def get_queryset(self):
        qs = Item.objects.filter(is_published=True).select_related("owner")
        self.filter_form = ItemFilterForm(self.request.GET or None)
        if self.filter_form.is_valid():
            data = self.filter_form.cleaned_data
            if data["q"]:
                qs = qs.filter(Q(name__icontains=data["q"]) | Q(description__icontains=data["q"]))
            if data["brand"]:
                qs = qs.filter(brand__iexact=data["brand"])
            if data["year"]:
                qs = qs.filter(year=data["year"])
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["filter_form"] = self.filter_form
        params = self.request.GET.copy()
        params.pop("page", None)
        context["querystring"] = params.urlencode()
        return context


class ItemDetailView(DetailView):
    template_name = "gallery/item_detail.html"
    context_object_name = "item"

    def get_queryset(self):
        qs = Item.objects.select_related("owner")
        if self.request.user.is_authenticated:
            return qs.filter(Q(is_published=True) | Q(owner=self.request.user))
        return qs.filter(is_published=True)


class MyItemListView(LoginRequiredMixin, ListView):
    template_name = "gallery/my_items.html"
    context_object_name = "items"
    paginate_by = 12

    def get_queryset(self):
        return Item.objects.filter(owner=self.request.user)


class ItemCreateView(LoginRequiredMixin, CreateView):
    model = Item
    form_class = ItemForm
    template_name = "gallery/item_form.html"

    def form_valid(self, form):
        form.instance.owner = self.request.user
        messages.success(self.request, "Item added.")
        return super().form_valid(form)


class OwnerRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Only the owner of an item may change or delete it."""

    def test_func(self):
        return self.get_object().owner_id == self.request.user.id


class ItemUpdateView(OwnerRequiredMixin, UpdateView):
    model = Item
    form_class = ItemForm
    template_name = "gallery/item_form.html"

    def form_valid(self, form):
        messages.success(self.request, "Item updated.")
        return super().form_valid(form)


class ItemDeleteView(OwnerRequiredMixin, DeleteView):
    model = Item
    template_name = "gallery/item_confirm_delete.html"
    success_url = reverse_lazy("gallery:my-items")

    def form_valid(self, form):
        self.object.image.delete(save=False)
        messages.success(self.request, "Item deleted.")
        return super().form_valid(form)
