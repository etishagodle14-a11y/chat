from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from .models import ChatRoom, Message

# 1. Index View: Contacts list dikhane ke liye
def index(request):
    if not request.user.is_authenticated:
        # Jab user login nahi hai, tabhi landing dikhao
        return render(request, 'chat/landing.html') 
    
    # Agar login hai, toh seedha contacts dikhao
    users = User.objects.exclude(id=request.user.id)
    return render(request, 'chat/index.html', {'users': users})
# 2. Chat Room View: Private aur Group dono handle karega
def room(request, room_name):
    if not request.user.is_authenticated:
        return redirect('login')

    # Safety Check: Agar room name mein '_' hai toh private chat logic
    if '_' in room_name:
        try:
            users_in_room = room_name.split('_')
            users_in_room.sort()
            # Unique ID/Name for the room
            unique_room_name = f"{users_in_room[0]}_{users_in_room[1]}"
            # Saamne wale user ka naam display ke liye
            display_name = room_name.replace(request.user.username, "").replace("_", "")
        except IndexError:
            # Agar format galat ho toh normal handle karein
            unique_room_name = room_name
            display_name = room_name
    else:
        # Normal room jaise 'lobby'
        unique_room_name = room_name
        display_name = room_name

    # Room dhoondein ya naya banayein
    room_obj, created = ChatRoom.objects.get_or_create(name=unique_room_name)
    
    # Purane messages database se load karein
    messages = Message.objects.filter(room=room_obj).order_by('timestamp')
    
    return render(request, 'chat/room.html', {
        'room_name': unique_room_name,
        'chat_messages': messages,
        'display_name': display_name
    })

# 3. Signup View
def signup_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('chat_index') 
    else:
        form = UserCreationForm()
    return render(request, 'chat/signup.html', {'form': form})

# 4. Login View
def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('chat_index') 
    else:
        form = AuthenticationForm()
    return render(request, 'chat/login.html', {'form': form})

# 5. Logout View
def logout_view(request):
    logout(request)
    return redirect('login')