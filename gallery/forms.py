from django import forms

from .models import Item


class ItemForm(forms.ModelForm):
    class Meta:
        model = Item
        fields = ["name", "brand", "year", "description", "image", "is_published"]
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}


class ItemFilterForm(forms.Form):
    q = forms.CharField(required=False, label="Search")
    brand = forms.CharField(required=False)
    year = forms.IntegerField(required=False, min_value=1900)
