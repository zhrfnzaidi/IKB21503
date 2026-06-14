from django.contrib import admin
from django.urls import path
from accounts import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard_view, name='dashboard'),

    # Member 2 — Inventory CRUD
    path('item/create/', views.item_create, name='item_create'),
    path('item/<int:item_id>/edit/', views.item_update, name='item_update'),
    path('item/<int:item_id>/delete/', views.item_delete, name='item_delete'),

    # Member 2 — Profile
    path('profile/', views.profile_view, name='profile'),

    # Member 2 — Admin panel
    path('admin-items/', views.admin_items_view, name='admin_items'),
    
    path('admin-logs/', views.view_logs, name='view_logs'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)