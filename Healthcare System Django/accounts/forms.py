from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

from .models import AccountProfile

User = get_user_model()


class AccountRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150)
    role = forms.ChoiceField(
        choices=(
            ("patient", "Patient"),
            ("doctor", "Doctor"),
        )
    )
    phone_number = forms.CharField(max_length=20, required=False)
    address = forms.CharField(widget=forms.Textarea(attrs={"rows": 3}), required=False)
    date_of_birth = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={"type": "date"}),
    )
    specialization = forms.CharField(max_length=100, required=False)
    license_number = forms.CharField(max_length=50, required=False)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = (
            "username",
            "email",
            "first_name",
            "last_name",
            "role",
            "phone_number",
            "address",
            "date_of_birth",
            "specialization",
            "license_number",
        )

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get("role") == "doctor":
            if not cleaned_data.get("specialization"):
                self.add_error("specialization", "Enter the doctor's specialization.")
            if not cleaned_data.get("license_number"):
                self.add_error("license_number", "Enter the doctor's license number.")
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.first_name = self.cleaned_data["first_name"]
        user.last_name = self.cleaned_data["last_name"]
        if commit:
            user.save()
            AccountProfile.objects.create(
                user=user,
                role=self.cleaned_data["role"],
                phone_number=self.cleaned_data["phone_number"],
                address=self.cleaned_data["address"],
                date_of_birth=self.cleaned_data["date_of_birth"],
                specialization=self.cleaned_data["specialization"],
                license_number=self.cleaned_data["license_number"],
            )
        return user
