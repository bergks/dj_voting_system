from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from votes.models import Poll
from .models import User


class PollInline(admin.TabularInline):
    model = Poll
    fields = ('question', 'status')
    readonly_fields = fields
    extra = 0
    can_delete = False
    show_change_link = True

    def has_add_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    inlines = [PollInline]
