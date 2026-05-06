# accounts/forms.py
from django import forms
from .models import User, SpecialistProfile
from phonenumber_field.formfields import PhoneNumberField

class PhoneAuthForm(forms.Form):
    phone = PhoneNumberField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+998 XX XXX XX XX'})
    )


class OTPVerifyForm(forms.Form):
    code = forms.CharField(max_length=6, widget=forms.TextInput(attrs={'class': 'form-control', 'autocomplete': 'one-time-code'}))


class CompleteRegistrationForm(forms.ModelForm):
    is_specialist = forms.BooleanField(required=False, label="Men mutaxassis (ijrochi) sifatida ro‘yxatdan o‘taman")

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'middle_name', 'address']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'middle_name': forms.TextInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['first_name'].required = True
        self.fields['last_name'].required = True


# accounts/forms.py
from app.models import Category, SubCategory

class SpecialistProfileForm(forms.ModelForm):
    categories = forms.ModelMultipleChoiceField(
        queryset=SubCategory.objects.filter(is_active=True),  # SubCategory ishlatilsin
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
        required=False,
        label="Mutaxassislik yo‘nalishlaringiz"
    )

    class Meta:
        model = SpecialistProfile
        fields = ['specialty', 'experience_years', 'about_me']
        widgets = {
            'specialty': forms.TextInput(attrs={'class': 'form-control'}),
            'experience_years': forms.NumberInput(attrs={'class': 'form-control'}),
            'about_me': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
        }

    
# accounts/forms.py
from django import forms
from app.models import Category

class CompleteRegistrationForm(forms.ModelForm):
    is_specialist = forms.BooleanField(required=False, label="Men mutaxassis (ijrochi) sifatida ro‘yxatdan o‘taman")
    
    categories = forms.ModelMultipleChoiceField(
        queryset=SubCategory.objects.filter(is_active=True),  # SubCategory
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
        required=False,
        label="Mutaxassislik yo‘nalishlaringiz (bir nechtasini tanlang)"
    )

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'middle_name', 'address']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['first_name'].required = True
        self.fields['last_name'].required = True