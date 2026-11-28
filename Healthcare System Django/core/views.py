from django.contrib.auth import login
from django.shortcuts import redirect, render

from accounts.forms import AccountRegistrationForm


def home_view(request):
    return render(request, "home.html")


def register_view(request):
    if request.method == "POST":
        form = AccountRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("home")
    else:
        form = AccountRegistrationForm()

    return render(request, "accounts/register.html", {"form": form})
