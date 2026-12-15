class DataMixin:
    title_page = None
    paginate_by = 5

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.extra_context = self.get_mixin_context(dict(self.extra_context or {}))

    def get_mixin_context(self, context, **kwargs):
        if self.title_page:
            context['title'] = self.title_page
        context.update(kwargs)
        return context


def show_debug_toolbar(request):
    from debug_toolbar.middleware import show_toolbar

    return (
        show_toolbar(request)
        and request.method == 'GET'
        and not request.path_info.startswith(('/admin/', '/users/'))
    )
