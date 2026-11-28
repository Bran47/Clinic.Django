from django.contrib import admin
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from core.views import home_view, register_view

admin.site.site_header = "Health Administration"
admin.site.site_title = "Health Administration"
admin.site.index_title = "Health Administration"

urlpatterns = [
    path("", home_view, name="home"),
    path("login/", LoginView.as_view(template_name="accounts/login.html"), name="login"),
    path("logout/", LogoutView.as_view(next_page="/"), name="logout"),
    path("register/", register_view, name="register"),
    path("admin/", admin.site.urls),
]
