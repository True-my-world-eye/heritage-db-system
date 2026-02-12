from django.contrib import admin
from django.urls import path, include
from system.views import MyTokenObtainPairView
from rest_framework_simplejwt.views import TokenRefreshView

urlpatterns = [
    # Django 内置后台管理入口
    path("admin/", admin.site.urls),
    
    # 业务 API 路由前缀
    # 将 system/urls.py 中的路由挂载到 /api/ 下
    path("api/", include("system.urls")),
    
    # JWT 认证接口
    # 登录 (获取 Token) - 使用自定义视图，返回更多用户信息
    path("api/token/", MyTokenObtainPairView.as_view(), name="token_obtain_pair"),
    # 刷新 Token - 使用 simplejwt 原生视图
    path("api/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
]
