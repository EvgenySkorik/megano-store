# from django.conf import settings
# from django.http import HttpResponsePermanentRedirect
#
#
class AppendSlashMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Для POST/PUT/PATCH/DELETE — просто добавляем слеш к пути
        if request.method in ('POST', 'PUT', 'PATCH', 'DELETE') and not request.path.endswith('/'):
            request.path_info += '/'

        return self.get_response(request)
