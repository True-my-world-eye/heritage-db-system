from django.urls import path, include
from rest_framework.routers import DefaultRouter
from system.views import (
    UserViewSet,
    HeritageViewSet,
    MediaViewSet,
    InteractionViewSet,
    InheritorViewSet,
    StatsView,
    AIChatView,
)

# 使用 DRF 的 DefaultRouter 自动生成 RESTful 风格的 URL
# 它会自动为 ViewSet 生成列表、详情、增删改查的路由配置
router = DefaultRouter()

# 注册各个视图集
# 例如：router.register("users", UserViewSet) 会生成 /users/, /users/{id}/ 等路由
router.register(r"users", UserViewSet)           # 用户管理
router.register(r"heritages", HeritageViewSet)   # 文化遗产管理
router.register(r"medias", MediaViewSet)         # 媒体资源管理
router.register(r"interactions", InteractionViewSet) # 互动记录管理
router.register(r"inheritors", InheritorViewSet) # 传承人申请管理
router.register(r"stats", StatsView, basename="stats") # 数据统计 (无对应 Model，需指定 basename)
router.register(r"ai", AIChatView, basename="ai") # AI 助手

urlpatterns = [
    # 将 Router 生成的路由包含进来
    path("", include(router.urls)),
]
