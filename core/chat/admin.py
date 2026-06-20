from django.contrib import admin
from .models import ChatRoom, Message

# ChatRoom ko register karein
admin.site.register(ChatRoom)

# Message ko register karein (Optional, par testing ke liye accha hai)
admin.site.register(Message)