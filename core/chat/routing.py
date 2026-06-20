from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    # as_view() ki jagah as_asgi() use hota hai ya sirf reference
    re_path(r'ws/chat/(?P<room_name>\w+)/$', consumers.ChatConsumer.as_asgi()),
]