def navigation_context(request):
    user = request.user
    return {
        'navigation_name': (user.first_name or user.username) if user.is_authenticated else '',
        'can_moderate_polls': user.has_perm('votes.moderate_poll'),
    }
