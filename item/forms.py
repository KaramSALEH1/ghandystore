from django import forms

from .models import Item, ItemRequest, ItemColor
from .shipping import ALEPPO, DELIVERY_METHODS, HOME_DELIVERY, PICKUP, find_branch

INPUT_CLASSES = 'input'
TEXTAREA_CLASSES = 'input min-h-28'

class NewItemForm(forms.ModelForm):
    class Meta:
        model = Item
        fields = ('category', 'name', 'description', 'price', 'accent_hex', 'image',)
        widgets = {
            'category': forms.Select(attrs={
                'class': INPUT_CLASSES
            }),
            'name': forms.TextInput(attrs={
                'class': INPUT_CLASSES
            }),
            'description': forms.Textarea(attrs={
                'class': TEXTAREA_CLASSES
            }),
            'price': forms.TextInput(attrs={
                'class': INPUT_CLASSES
            }),
            'accent_hex': forms.TextInput(attrs={
                'class': INPUT_CLASSES,
                'placeholder': '#C79D4C'
            }),
            'image': forms.FileInput(attrs={
                'class': INPUT_CLASSES
            })
        }

class EditItemForm(forms.ModelForm):
    class Meta:
        model = Item
        fields = ('name', 'description', 'price', 'accent_hex', 'image', 'is_sold')
        widgets = {
            'name': forms.TextInput(attrs={
                'class': INPUT_CLASSES
            }),
            'description': forms.Textarea(attrs={
                'class': TEXTAREA_CLASSES
            }),
            'price': forms.TextInput(attrs={
                'class': INPUT_CLASSES
            }),
            'accent_hex': forms.TextInput(attrs={
                'class': INPUT_CLASSES,
                'placeholder': '#C79D4C'
            }),
            'image': forms.FileInput(attrs={
                'class': INPUT_CLASSES
            })
        }

class ItemRequestForm(forms.ModelForm):
    # Rendered by item/partials/delivery_fields.html; see item/shipping.py.
    delivery_method = forms.ChoiceField(choices=DELIVERY_METHODS)
    governorate = forms.CharField(required=False)
    branch = forms.CharField()
    address = forms.CharField(required=False, max_length=255)

    class Meta:
        model = ItemRequest
        fields = ('color', 'customer_name', 'customer_phone')
        widgets = {
            'color': forms.Select(attrs={
                'class': INPUT_CLASSES,
                'id': 'id_color'
            }),
            'customer_name': forms.TextInput(attrs={
                'class': INPUT_CLASSES,
                'placeholder': 'الاسم الثلاثي الكامل'
            }),
            'customer_phone': forms.TextInput(attrs={
                'class': INPUT_CLASSES,
                'placeholder': 'رقم الهاتف للتواصل',
                'type': 'tel'
            }),
        }
        labels = {
            'color': 'Color',
            'customer_name': 'Name',
            'customer_phone': 'Phone Number',
        }
    
    def __init__(self, *args, **kwargs):
        self.item = kwargs.pop('item', None)
        super().__init__(*args, **kwargs)
        
        # Set color queryset based on item
        if self.item:
            self.fields['color'].queryset = ItemColor.objects.filter(
                item=self.item, 
                is_sold_out=False
            ).order_by('name')
            if self.fields['color'].queryset.exists():
                self.fields['color'].required = True
            else:
                self.fields['color'].required = False
                self.fields['color'].widget.attrs['class'] = 'hidden'
        else:
            self.fields['color'].queryset = ItemColor.objects.none()
            self.fields['color'].required = False
        
    def clean(self):
        cleaned_data = super().clean()
        color = cleaned_data.get('color')
        
        if color and self.item:
            if color.item != self.item:
                raise forms.ValidationError({
                    'color': 'Selected color does not belong to this item.'
                })
            if color.is_sold_out:
                raise forms.ValidationError({
                    'color': 'This color is sold out.'
                })

        method = cleaned_data.get('delivery_method')
        branch_name = cleaned_data.get('branch')
        if method and branch_name:
            self.delivery_lines = self._build_delivery_lines(method, branch_name)
        
        return cleaned_data

    def _build_delivery_lines(self, method, branch_name):
        """Validate the delivery choice and return its WhatsApp message lines."""
        if method == ALEPPO:
            if branch_name not in (PICKUP, HOME_DELIVERY):
                raise forms.ValidationError({'branch': 'طريقة التسليم غير صحيحة.'})
            lines = [f'المحافظة: {ALEPPO}', f'طريقة التسليم: {branch_name}']
            if branch_name == HOME_DELIVERY:
                address = self.cleaned_data.get('address')
                if not address:
                    raise forms.ValidationError({'address': 'من فضلك أدخل عنوانك في حلب.'})
                lines.append(f'العنوان: {address}')
            return lines

        governorate = self.cleaned_data.get('governorate')
        branch = find_branch(method, governorate, branch_name)
        if not branch:
            raise forms.ValidationError({'branch': 'الفرع المختار غير متوفر.'})
        lines = [f'شركة الشحن: {method}', f'المحافظة: {governorate}', f"الفرع: {branch['name']}"]
        if branch['address']:
            lines.append(f"عنوان الفرع: {branch['address']}")
        if branch['phone']:
            lines.append(f"هاتف الفرع: {branch['phone']}")
        return lines
