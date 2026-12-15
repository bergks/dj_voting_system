from django.contrib import admin
from django.db.models import Count
from .models import Poll


@admin.register(Poll)
class PollAdmin(admin.ModelAdmin):
    list_display = (
        'question',
        'description',
        'author',
        'status',
    )

    search_fields = ('question', )
    list_filter = ('status', )
    fields = ('question', 'description', 'author', 'choices', 'status', 'created_at', 'votes_count')
    readonly_fields = fields
    actions = None

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(total_votes=Count('votes'))

    @admin.display(description='Всего голосов')
    def votes_count(self, obj):
        return obj.total_votes

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return super().has_delete_permission(request, obj) and (
            request.user.has_perm('votes.moderate_poll') if obj is None else obj.can_delete(request.user)
        )

    def get_deleted_objects(self, objs, request):
        polls = list(objs)
        return [str(poll) for poll in polls], {'Голосования': len(polls)}, set(), []
