
from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('', views.home, name='home'),
    
    path('rooms/', views.rooms, name='rooms'),
    path('room/<int:room_id>/', views.room_detail, name='room_detail'),

    path('book/', views.book_room, name='book_room'),

    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('login/', views.login_view, name='login'),
    
    path('register/', views.register_view,name='register'),
    path('logout/', views.logout_view, name='logout'),

    path(
        'payment/<int:booking_id>/',
        views.payment_view,
        name='payment'
    ),
 
]
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )


    
