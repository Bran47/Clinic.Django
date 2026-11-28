from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from django.contrib.auth.models import User

from .models import AccountProfile


class AccountProfileInline(admin.StackedInline):
    model = AccountProfile
    can_delete = False
    extra = 0


class UserAdmin(DjangoUserAdmin):
    inlines = (AccountProfileInline,)
    list_display = DjangoUserAdmin.list_display + ("account_role",)

    @admin.display(description="Role")
    def account_role(self, user):
        profile = getattr(user, "account_profile", None)
        return profile.get_role_display() if profile else "Not assigned"


admin.site.unregister(User)
admin.site.register(User, UserAdmin)
