# -*- coding: utf-8 -*-
from __future__ import unicode_literals
from django.conf.urls import include, path
from django.contrib import admin

urlpatterns = [
    # Examples:
    # url(r'^$', 'sample.views.home', name='home'),
    # url(r'^blog/', include('blog.urls')),

    path('friendship/', include('friendship.urls')),

    path('admin/', include(admin.site.urls)),
]
