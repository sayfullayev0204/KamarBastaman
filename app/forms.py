from django import forms
from .models import Service, PaymentReceipt,SubCategory


from django import forms
from .models import Service, SubCategory

class ServiceCreateForm(forms.ModelForm):
    class Meta:
        model = Service
        fields = ['category', 'subcategory', 'title', 'description', 'price', 'price_type', 'address',
                  'contact_phone', 'contact_telegram', 'contact_whatsapp']  # qo‘shildi
        widgets = {
            'category': forms.Select(attrs={'class': 'form-control'}),
            'subcategory': forms.Select(attrs={'class': 'form-control'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'price': forms.NumberInput(attrs={'class': 'form-control'}),
            'price_type': forms.Select(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'contact_phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+998 XX XXX XX XX'}),
            'contact_telegram': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'username'}),
            'contact_whatsapp': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+998 XX XXX XX XX'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Avval barcha subkategoriyalarni tozalaymiz
        self.fields['subcategory'].queryset = SubCategory.objects.none()
        
        # Agar instance mavjud bo‘lsa (tahrirlash), uning kategoriyasiga mos subkategoriyalarni olamiz
        if self.instance and self.instance.pk:
            category = self.instance.category
            if category:
                self.fields['subcategory'].queryset = SubCategory.objects.filter(category=category, is_active=True)
            # Formaga tanlangan subkategoriya qiymatini saqlaymiz
            if self.instance.subcategory:
                self.initial['subcategory'] = self.instance.subcategory.pk

        # Agar POST ma’lumotlarida category kelsa (create yoki editda o‘zgartirilganda)
        if 'category' in self.data:
            try:
                category_id = int(self.data.get('category'))
                self.fields['subcategory'].queryset = SubCategory.objects.filter(category_id=category_id, is_active=True)
            except (ValueError, TypeError):
                pass
        # Agar formada initial category bo‘lsa lekin POST bo‘lmasa (GET da tahrirlash)
        elif 'category' in self.initial:
            category_id = self.initial['category']
            if category_id:
                self.fields['subcategory'].queryset = SubCategory.objects.filter(category_id=category_id, is_active=True)

# services/forms.py
class PaymentReceiptForm(forms.ModelForm):
    class Meta:
        model = PaymentReceipt
        fields = ['amount', 'receipt_image', 'comment']
        widgets = {
            'amount': forms.NumberInput(attrs={'class': 'form-control'}),
            'comment': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }