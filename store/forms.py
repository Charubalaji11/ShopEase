from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from django.core.validators import RegexValidator
from .models import Order

class RegisterForm(UserCreationForm):
    first_name = forms.CharField(label="Name", max_length=100)
    email = forms.EmailField(max_length=150)
    class Meta:
        model = User
        fields = ["first_name", "email"]
    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(username=email).exists() or User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("This email is already registered. Log in instead.")
        self.instance.username = email
        return email

class LoginForm(AuthenticationForm):
    username = forms.CharField(label="Email (admins: username)")
    def clean_username(self):
        value = self.cleaned_data["username"]
        return value.lower() if "@" in value else value

class CheckoutForm(forms.ModelForm):
    phone = forms.CharField(validators=[RegexValidator(r"^[6-9]\d{9}$", "Enter a 10-digit Indian mobile number.")])
    pincode = forms.CharField(validators=[RegexValidator(r"^[1-9]\d{5}$", "Enter a 6-digit PIN code.")])
    class Meta:
        model = Order
        fields = ["full_name", "phone", "address", "city", "pincode"]
        widgets = {"address": forms.Textarea(attrs={"rows": 3})}
