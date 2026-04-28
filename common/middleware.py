# from django.conf import settings
# from django.http import HttpResponsePermanentRedirect
#
#
# class SlashMiddleware:
#     """Мидлвеер для добавления '/' к пути, если его нет"""
#     def __init__(self, get_response):
#         self.get_response = get_response
#
#     def __call__(self, request):
#         if not settings.APPEND_SLASH:
#             return self.get_response(request)
#
#         if request.method == 'POST' and not request.path.endswith('/'):
#             return HttpResponsePermanentRedirect(request.path + '/')
#
#         return self.get_response(request)
