try:
    from django.conf.urls import path, re_path
except ImportError:
    from django.urls import path
from friendship.views import view_friends, friendship_add_friend, friendship_accept, \
    friendship_reject, friendship_cancel, friendship_request_list, \
    friendship_request_list_rejected, friendship_requests_detail, followers,\
    following, follower_add, follower_remove, all_users

urlpatterns = [
    path('users/', all_users, name='friendship_view_users'),
    path('friends/<str:username>/', view_friends, name='friendship_view_friends'),
    path('friend/add/<str:to_username>/', friendship_add_friend,name='friendship_add_friend'),
    path('friend/add/<str:to_username>/', friendship_add_friend, name='friendship_add_friend'),
    path('friend/accept/<int:friendship_request_id>/', friendship_accept,name='friendship_accept'),
    path('friend/reject/<int:friendship_request_id>/', friendship_reject, name='friendship_reject'),
    path('friend/cancel/<int:friendship_request_id>/', friendship_cancel, name='friendship_cancel'),
    path('friend/requests/', friendship_request_list, name='friendship_request_list'),
    path('friend/requests/rejected/', friendship_request_list_rejected, name='friendship_requests_rejected'),
    path('friend/request/<int:friendship_request_id>/', friendship_requests_detail, name='friendship_requests_detail'),
    path('followers/<str:username>/', followers, name='friendship_followers'),
    path('following/<str:username>/', following, name='friendship_following'),
    path('follower/add/<str:followee_username>/', follower_add, name='follower_add'),
    path('follower/remove/<str:followee_username>/', follower_remove, name='follower_remove'),
]
