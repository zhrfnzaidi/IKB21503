from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import UserProfile, InventoryItem
from django.conf import settings
import os
import uuid
import re

BASE_DIR = settings.BASE_DIR

def register_view(request):
    if request.method == "POST":
        u = request.POST.get('username') or ""
        p = request.POST.get('password') or ""
        
        if User.objects.filter(username=u).exists():
            messages.error(request, "An error occurred with registration parameters.")
            return render(request, 'register.html')
            
        if len(p) < 6:
            messages.error(request, "Password must be at least 6 characters long.")
            return render(request, 'register.html')
        
        user = User.objects.create_user(username=u, password=p)
        UserProfile.objects.create(user=user, role='normal') 
        return redirect('login')
        
    return render(request, 'register.html')

def login_view(request):
    if request.method == "POST":
        u = request.POST.get('username') or ""
        p = request.POST.get('password') or ""

        user = authenticate(request, username=u, password=p)
        if user is not None:
            login(request, user)
            security_logger.info(f"LOGIN SUCCESS - user: {u} - IP: {request.META.get('REMOTE_ADDR')}")
            return redirect('dashboard')
        else:
            security_logger.warning(f"LOGIN FAILED - username: {u} - IP: {request.META.get('REMOTE_ADDR')}")
            messages.error(request, "Invalid username or password configuration.")

    return render(request, 'login.html')

def logout_view(request):
    logout(request)
    return redirect('login')

@login_required(login_url='/login/')
def dashboard_view(request):
    profile = UserProfile.objects.get(user=request.user)
    user_items = InventoryItem.objects.filter(created_by=request.user)
    return render(request, 'dashboard.html', {
        'items': user_items,
        'profile': profile
    })

@login_required(login_url='/login/')
def item_create(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        description = request.POST.get('description', '').strip()
        quantity = request.POST.get('quantity', '0').strip()
        price = request.POST.get('price', '0').strip()
        image_file = request.FILES.get('image')

        if not re.match(r'^[\w\s\-.,!?]{1,200}$', name):
            messages.error(request, "Invalid item name. Use letters, numbers or basic punctuation only.")
            return render(request, 'item_form.html', {'action': 'Create'})

        if len(description) > 1000:
            messages.error(request, "Description too long (max 1000 characters).")
            return render(request, 'item_form.html', {'action': 'Create'})

        if not quantity.isdigit() or int(quantity) < 0:
            messages.error(request, "Quantity must be a positive number.")
            return render(request, 'item_form.html', {'action': 'Create'})

        try:
            price_val = float(price)
            if price_val < 0:
                raise ValueError
        except ValueError:
            messages.error(request, "Invalid price value.")
            return render(request, 'item_form.html', {'action': 'Create'})

        # --- File Upload Security checks ---
        if image_file:
            # 1. Check extension (whitelist)
            ext = os.path.splitext(image_file.name)[1].lower()
            allowed_extensions = ['.jpg', '.jpeg', '.png']
            if ext not in allowed_extensions:
                messages.error(request, "Invalid file type. Only JPG and PNG images are allowed.")
                return render(request, 'item_form.html', {'action': 'Create'})

            # 2. Check actual MIME type (not just extension/trusted header)
            allowed_mime_types = ['image/jpeg', 'image/png']
            if image_file.content_type not in allowed_mime_types:
                messages.error(request, "Invalid file content type.")
                return render(request, 'item_form.html', {'action': 'Create'})

            # 3. Check file size (max 2MB)
            max_size = 2 * 1024 * 1024
            if image_file.size > max_size:
                messages.error(request, "Image file too large. Maximum size is 2MB.")
                return render(request, 'item_form.html', {'action': 'Create'})

        item = InventoryItem.objects.create(
            name=name,
            description=description,
            quantity=int(quantity),
            price=price_val,
            created_by=request.user
        )
        security_logger.info(f"ITEM CREATED - id: {item.id} - name: {item.name} - by: {request.user.username}")

        # Save image (filename auto-randomized via inventory_image_path in models.py)
        if image_file:
            item.image = image_file
            item.save()

        messages.success(request, "Item created successfully.")
        return redirect('dashboard')

    return render(request, 'item_form.html', {'action': 'Create'})

@login_required(login_url='/login/')
def item_update(request, item_id):
    item = get_object_or_404(InventoryItem, id=item_id)

    profile = UserProfile.objects.get(user=request.user)
    if item.created_by != request.user and profile.role != 'admin':
        return render(request, '403.html', status=403)

    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        description = request.POST.get('description', '').strip()
        quantity = request.POST.get('quantity', '0').strip()
        price = request.POST.get('price', '0').strip()

        if not re.match(r'^[\w\s\-.,!?]{1,200}$', name):
            messages.error(request, "Invalid item name format.")
            return render(request, 'item_form.html', {'action': 'Update', 'item': item})

        if not quantity.isdigit() or int(quantity) < 0:
            messages.error(request, "Quantity must be a positive number.")
            return render(request, 'item_form.html', {'action': 'Update', 'item': item})

        try:
            price_val = float(price)
            if price_val < 0:
                raise ValueError
        except ValueError:
            messages.error(request, "Invalid price value.")
            return render(request, 'item_form.html', {'action': 'Update', 'item': item})

        image_file = request.FILES.get('image')
        if image_file:
            ext = os.path.splitext(image_file.name)[1].lower()
            allowed_extensions = ['.jpg', '.jpeg', '.png']
            if ext not in allowed_extensions:
                messages.error(request, "Invalid file type. Only JPG and PNG images are allowed.")
                return render(request, 'item_form.html', {'action': 'Update', 'item': item})

            allowed_mime_types = ['image/jpeg', 'image/png']
            if image_file.content_type not in allowed_mime_types:
                messages.error(request, "Invalid file content type.")
                return render(request, 'item_form.html', {'action': 'Update', 'item': item})

            max_size = 2 * 1024 * 1024
            if image_file.size > max_size:
                messages.error(request, "Image file too large. Maximum size is 2MB.")
                return render(request, 'item_form.html', {'action': 'Update', 'item': item})

            item.image = image_file

        item.name = name
        item.description = description
        item.quantity = int(quantity)
        item.price = price_val
        item.save()
        security_logger.info(f"ITEM UPDATED - id: {item.id} - name: {item.name} - by: {request.user.username}")
        messages.success(request, "Item updated.")
        messages.success(request, "Item updated.")
        return redirect('dashboard')

    return render(request, 'item_form.html', {'action': 'Update', 'item': item})

@login_required(login_url='/login/')
def item_delete(request, item_id):
    item = get_object_or_404(InventoryItem, id=item_id)

    profile = UserProfile.objects.get(user=request.user)
    if item.created_by != request.user and profile.role != 'admin':
        return render(request, '403.html', status=403)

    if request.method == 'POST':
        security_logger.info(f"ITEM DELETED - id: {item.id} - name: {item.name} - by: {request.user.username}")
        item.delete()
        messages.success(request, "Item deleted.")
        return redirect('dashboard')

    return render(request, 'item_confirm_delete.html', {'item': item})

@login_required(login_url='/login/')
def profile_view(request):
    profile = UserProfile.objects.get(user=request.user)

    if request.method == 'POST':
        email = request.POST.get('email', '').strip()

        if not re.match(r'^[\w.\-+]+@[\w.\-]+\.[a-zA-Z]{2,}$', email):
            messages.error(request, "Invalid email format.")
            return render(request, 'profile.html', {'profile': profile})

        request.user.email = email
        request.user.save()
        messages.success(request, "Profile updated.")

    return render(request, 'profile.html', {'profile': profile})

@login_required(login_url='/login/')
def admin_items_view(request):
    try:
        profile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        return render(request, '403.html', status=403)

    if profile.role != 'admin':
        return render(request, '403.html', status=403)

    all_items = InventoryItem.objects.all().select_related('created_by')
    return render(request, 'admin_items.html', {'items': all_items})

import logging

security_logger = logging.getLogger('security')

@login_required(login_url='/login/')
def view_logs(request):
    try:
        profile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        return render(request, '403.html', status=403)

    if profile.role != 'admin':
        return render(request, '403.html', status=403)

    log_path = BASE_DIR / 'logs' / 'security.log'
    log_lines = []
    try:
        with open(log_path, 'r', encoding='utf-8') as f:
            log_lines = f.readlines()[-200:]  # last 200 lines
    except FileNotFoundError:
        log_lines = ["No logs found yet."]

    log_lines.reverse()  # newest first

    return render(request, 'view_logs.html', {'log_lines': log_lines})