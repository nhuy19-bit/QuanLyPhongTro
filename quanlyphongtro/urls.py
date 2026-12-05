"""
URL configuration for quanlyphongtro project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, re_path
from quanly import views
from quanly.views import hopdong_pdf

from django.conf import settings
from django.conf.urls.static import static

from quanly.views import (
    home,
    dang_nhap,
    dang_xuat,
    dashboard,
    admin_dashboard,
    phong_cua_toi,
    hopdong_pdf,
    hop_dong_cua_toi,
    dien_nuoc_cua_toi,
    thanh_toan_cua_toi,
    thong_bao_cua_toi,
    danh_dau_thong_bao_da_doc,
)


urlpatterns = [
    path('hop-dong-cua-toi/<int:hopdong_id>/dong-y/', views.dong_y_chinh_sach, name='dong_y_chinh_sach'),
    path(
        'admin/thong-bao/<int:thong_bao_id>/da-doc/',
        views.danh_dau_da_doc_admin,
        name='danh_dau_da_doc_admin',
    ),

    path(
    'admin/quanly/hopdong/<int:hopdong_id>/pdf/',
    hopdong_pdf,
    name='hopdong_pdf',
    ),

    re_path(r'^admin/$', admin_dashboard, name='admin_dashboard'),

    path(
        'admin/thong-ke/',
        views.thong_ke,
        name='thong_ke'
    ),

    path('admin/', admin.site.urls),

    path(
        'phong/',
        views.danh_sach_phong,
        name='phong_list'
    ),

    path(
        'phong/them/',
        views.them_phong,
        name='them_phong'
    ),

    path(
        'phong/sua/<int:id>/',
        views.sua_phong,
        name='sua_phong'
    ),

    path(
        'phong/xoa/<int:id>/',
        views.xoa_phong,
        name='xoa_phong'
    ),

    path(
        'phong-cua-toi/',
        phong_cua_toi,
        name='phong_cua_toi'
    ),

    path(
        'hop-dong-cua-toi/<int:hopdong_id>/pdf/',
        hopdong_pdf,
        name='hopdong_pdf_nguoi_thue',
    ),

    path(
        'hop-dong-cua-toi/',
        hop_dong_cua_toi,
        name='hop_dong_cua_toi'
    ),

    path(
        'dien-nuoc-cua-toi/',
        dien_nuoc_cua_toi,
        name='dien_nuoc_cua_toi'
    ),

    path(
        'thanh-toan-cua-toi/',
        thanh_toan_cua_toi,
        name='thanh_toan_cua_toi'
    ),

    path(
        'thanh-toan/<int:thanh_toan_id>/gui-hoa-don/',
        views.gui_hoa_don_thanh_toan,
        name='gui_hoa_don_thanh_toan'
    ),

    path('', home, name='home'),

    path('dang-nhap/', dang_nhap, name='login'),

    path('dang-xuat/', dang_xuat, name='logout'),

    path('dashboard/', dashboard, name='dashboard'),

    path(
        'thong-bao-cua-toi/',
        thong_bao_cua_toi,
        name='thong_bao_cua_toi'
    ),

    path(
        'thong-bao/<int:thong_bao_id>/da-doc/',
        danh_dau_thong_bao_da_doc,
        name='danh_dau_thong_bao_da_doc'
    ),

    path(
        'thong-tin-ca-nhan/',
        views.thong_tin_ca_nhan,
        name='thong_tin_ca_nhan'
    ),
]
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )