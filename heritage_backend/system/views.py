from rest_framework import viewsets, filters, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView
from django.conf import settings
from django.db.models import Count, Avg
import oss2
import uuid
import os
import datetime

from system.models import (
    User,
    Heritage,
    Media,
    Interaction,
    Inheritor,
    AuditStatus,
    HeritageStatus,
    HeritageType,
)
from system.serializers import (
    UserSerializer,
    HeritageSerializer,
    MediaSerializer,
    InteractionSerializer,
    InheritorSerializer,
    MyTokenObtainPairSerializer,
)
from system.permissions import (
    IsAdminUser,
    IsInheritorUser,
    IsAdminOrReadOnly,
    IsOwnerOrReadOnly,
)
from utils.oss import OSSUploader
import requests
from http import HTTPStatus
from dashscope import Application


class MyTokenObtainPairView(TokenObtainPairView):
    """
    自定义登录视图
    使用自定义的 Serializer，在登录成功后返回更多用户信息。
    """

    serializer_class = MyTokenObtainPairSerializer


class AIChatView(viewsets.ViewSet):
    """
    AI 助手接口视图

    提供与大模型对话的能力，目前集成了阿里云百炼 (DashScope)。
    前端发送 Prompt，后端代理请求 AI 服务并返回结果。
    """

    permission_classes = [permissions.IsAuthenticated]  # 仅登录用户可用

    @action(detail=False, methods=["post"])
    def chat(self, request):
        """
        处理对话请求
        POST /api/ai/chat/
        Body: { "prompt": "用户的问题..." }
        """
        prompt = request.data.get("prompt")
        if not prompt:
            return Response(
                {"error": "Prompt is required"}, status=status.HTTP_400_BAD_REQUEST
            )

        try:
            # 使用 dashscope SDK 调用百炼应用
            # 需要在 settings.py 中配置 API_KEY 和 APP_ID
            response = Application.call(
                api_key=settings.DASHSCOPE_API_KEY,
                app_id=settings.DASHSCOPE_APP_ID,
                prompt=prompt,
            )

            if response.status_code != HTTPStatus.OK:
                # 记录错误日志，方便排查
                print(f"DashScope Error: request_id={response.request_id}")
                print(f"code={response.status_code}")
                print(f"message={response.message}")
                return Response(
                    {
                        "error": response.message,
                        "code": response.code,
                        "details": "请参考后端日志获取更多信息",
                    },
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                )
            else:
                # 返回成功结果
                return Response(
                    {
                        "output": {"text": response.output.text},
                        "request_id": response.request_id,
                    }
                )

        except Exception as e:
            print(f"Internal AI Error: {str(e)}")
            return Response(
                {"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class UserViewSet(viewsets.ModelViewSet):
    """
    用户管理视图集
    处理用户的增删改查、头像上传、角色分配等逻辑。
    """

    queryset = User.objects.all()
    serializer_class = UserSerializer

    def get_permissions(self):
        """
        动态权限配置：
        - 注册 (create): 允许任何人访问 (AllowAny)
        - 其他操作: 必须登录 (IsAuthenticated)
        """
        if self.action in ["create"]:  # 注册
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]

    @action(detail=False, methods=["get"])
    def me(self, request):
        """
        获取当前登录用户的信息
        GET /api/users/me/
        """
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)

    @action(detail=False, methods=["post"])
    def upload_avatar(self, request):
        """
        上传用户头像
        POST /api/users/upload_avatar/
        Form-Data: file=<image_file>
        """
        file_obj = request.FILES.get("file")
        if not file_obj:
            return Response(
                {"error": "No file uploaded"}, status=status.HTTP_400_BAD_REQUEST
            )

        try:
            # 使用封装好的 OSS 工具上传文件
            uploader = OSSUploader()
            url = uploader.upload_file(file_obj, prefix="avatars")

            # 将返回的 URL 更新到当前用户的头像字段
            user = request.user
            user.userAvatar = url
            user.save()

            return Response({"url": url})
        except Exception as e:
            return Response(
                {"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @action(detail=True, methods=["post"], permission_classes=[IsAdminUser])
    def assign_role(self, request, pk=None):
        """
        管理员分配角色接口
        POST /api/users/{id}/assign_role/
        Body: { "role": "admin" | "inheritor" | "user" }
        """
        user = self.get_object()
        role = request.data.get("role")
        if role in ["user", "inheritor", "admin"]:
            user.userRole = role
            user.save()
            return Response({"status": "role assigned"})
        return Response({"error": "invalid role"}, status=status.HTTP_400_BAD_REQUEST)


class HeritageViewSet(viewsets.ModelViewSet):
    """
    文化遗产管理视图集

    提供标准的 RESTful 接口：
    - GET /heritages/: 列表 (支持分页、搜索、筛选)
    - POST /heritages/: 新增
    - GET /heritages/{id}/: 详情
    - PUT/PATCH /heritages/{id}/: 修改
    - DELETE /heritages/{id}/: 删除
    """

    queryset = Heritage.objects.all().order_by("-createTime")
    serializer_class = HeritageSerializer

    # 权限控制：管理员可任意操作，普通用户只能查看 (ReadOnly)
    permission_classes = [IsAdminOrReadOnly]

    # 过滤器配置：支持按关键词搜索、按字段排序
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    # 指定搜索字段：遗产名称、地址、简介
    search_fields = ["heritageName", "address", "introduction"]

    def perform_create(self, serializer):
        """
        重写创建逻辑：自动将当前登录用户记录为创建人
        """
        serializer.save(createBy=self.request.user)

    def get_queryset(self):
        """
        重写查询集逻辑：支持按 type 参数进行精确筛选
        URL: /heritages/?type=intangible
        """
        queryset = super().get_queryset()
        type_param = self.request.query_params.get("type")
        if type_param:
            queryset = queryset.filter(heritageType=type_param)
        return queryset


class MediaViewSet(viewsets.ModelViewSet):
    """
    媒体资源管理视图集
    主要处理图片/视频上传到 OSS 并记录到数据库。
    """

    queryset = Media.objects.all()
    serializer_class = MediaSerializer
    permission_classes = [IsAdminOrReadOnly]

    def create(self, request, *args, **kwargs):
        """
        自定义创建方法：
        1. 接收前端上传的文件和关联遗产ID
        2. 调用 OSS 工具类上传文件到云端
        3. 获取 URL 后，在数据库创建 Media 记录
        """
        file_obj = request.FILES.get("file")  # 获取文件对象
        heritage_id = request.data.get("heritage")  # 获取关联遗产ID
        media_type = request.data.get("mediaType", "image")

        if not file_obj or not heritage_id:
            return Response(
                {"error": "file and heritage id required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            # 上传到 OSS
            uploader = OSSUploader()
            url = uploader.upload_file(file_obj, prefix="heritage")

            # 创建数据库记录
            media = Media.objects.create(
                heritage_id=heritage_id,
                mediaType=media_type,
                mediaUrl=url,
                fileSize=file_obj.size,  # 记录文件大小
                fileFormat=os.path.splitext(file_obj.name)[1].strip(
                    "."
                ),  # 记录文件后缀
                uploader=request.user,  # 记录上传者
            )
            return Response(MediaSerializer(media).data, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response(
                {"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class InteractionViewSet(viewsets.ModelViewSet):
    """
    互动管理视图集 (收藏/打卡)
    """

    queryset = Interaction.objects.all().order_by("-interactionTime")
    serializer_class = InteractionSerializer
    # 权限：必须登录，且只能操作属于自己的记录 (IsOwnerOrReadOnly)
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrReadOnly]
    filter_backends = [filters.SearchFilter]
    search_fields = ["content"]

    def create(self, request, *args, **kwargs):
        """
        创建互动记录的 Toggle (开关) 逻辑：
        - 前端点击“收藏”按钮。
        - 后端检查：如果该用户已经收藏过该遗产 -> 执行删除 (取消收藏)。
        - 如果未收藏 -> 执行创建 (添加收藏)。
        这种设计简化了前端逻辑，只需调用同一个接口即可完成状态切换。
        """
        user = request.user
        # 兼容前端可能传 heritage_id 或 heritage
        heritage_id = request.data.get("heritage_id") or request.data.get("heritage")
        interaction_type = request.data.get("interactionType")

        if not heritage_id or not interaction_type:
            return Response(
                {"error": "heritage_id and interactionType required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # 检查是否已存在记录
        exists = Interaction.objects.filter(
            user=user, heritage_id=heritage_id, interactionType=interaction_type
        ).first()

        if exists:
            # 存在 -> 删除 -> 返回状态 deleted
            exists.delete()
            return Response(
                {"status": "deleted", "message": "已取消"}, status=status.HTTP_200_OK
            )
        else:
            # 不存在 -> 创建 -> 返回新记录
            return super().create(request, *args, **kwargs)

    def perform_create(self, serializer):
        """自动关联当前用户"""
        serializer.save(user=self.request.user)

    @action(detail=False, methods=["get"])
    def my_interactions(self, request):
        """
        获取当前登录用户的互动记录列表
        GET /api/interactions/my_interactions/
        """
        queryset = self.queryset.filter(user=request.user)

        # 支持分页
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


class InheritorViewSet(viewsets.ModelViewSet):
    """
    传承人申请管理视图集
    """

    queryset = Inheritor.objects.all()
    serializer_class = InheritorSerializer
    # 权限配置：
    # 1. 任何人(包括游客)可读 (ReadOnly)
    # 2. 登录用户可申请 (Authenticated)
    # 3. 只有记录拥有者或管理员可修改/删除 (IsOwner)
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]

    def get_queryset(self):
        """
        根据用户角色动态返回查询集：
        1. 匿名用户：只能查看已通过审核(PASSED)的传承人列表。
        2. 管理员：可以查看所有申请(包括待审核、已驳回)。
        3. 普通登录用户：可以看到所有人已通过的 + 自己提交的所有申请。
        """
        user = self.request.user

        # 1. 匿名用户
        if not user.is_authenticated:
            return Inheritor.objects.filter(auditStatus=AuditStatus.PASSED)

        # 2. 管理员
        if user.userRole == "admin" or user.is_staff:
            return Inheritor.objects.all()

        # 3. 普通登录用户
        return Inheritor.objects.filter(
            auditStatus=AuditStatus.PASSED
        ) | Inheritor.objects.filter(user=user)

    def perform_create(self, serializer):
        """
        提交申请时：
        1. 自动关联当前用户
        2. 强制设置状态为 PENDING (待审核)，防止用户直接提交 PASSED 状态
        """
        serializer.save(user=self.request.user, auditStatus=AuditStatus.PENDING)

    @action(detail=True, methods=["post"], permission_classes=[IsAdminUser])
    def audit(self, request, pk=None):
        """
        管理员审核接口
        POST /api/inheritors/{id}/audit/
        Body: { "status": "passed" | "rejected" }
        """
        inheritor = self.get_object()
        status_val = request.data.get("status")

        if status_val in ["passed", "rejected"]:
            inheritor.auditStatus = status_val
            inheritor.auditTime = datetime.datetime.now()
            inheritor.save()

            # 如果审核通过，自动将该用户的角色升级为“传承人”
            if status_val == "passed":
                inheritor.user.userRole = "inheritor"
                inheritor.user.save()

            return Response({"status": "audited"})
        return Response({"error": "invalid status"}, status=status.HTTP_400_BAD_REQUEST)


class StatsView(viewsets.ViewSet):
    """
    数据统计视图 (Dashboard)
    为后台首页或前台展示提供统计数据。
    """

    permission_classes = [permissions.AllowAny]  # 公开接口

    @action(detail=False, methods=["get"])
    def dashboard(self, request):
        """
        获取仪表盘聚合数据
        GET /api/stats/dashboard/
        """
        # 统计各表总数
        total_heritages = Heritage.objects.count()
        total_users = User.objects.count()
        total_interactions = Interaction.objects.count()
        # 仅统计已通过审核的传承人
        total_inheritors = Inheritor.objects.filter(
            auditStatus=AuditStatus.PASSED
        ).count()

        # 聚合查询：按遗产类型分组统计数量
        # 返回格式示例: [{'heritageType': 'building', 'count': 10}, ...]
        type_dist = Heritage.objects.values("heritageType").annotate(
            count=Count("heritageId")
        )

        return Response(
            {
                "total_heritages": total_heritages,
                "total_users": total_users,
                "total_interactions": total_interactions,
                "total_inheritors": total_inheritors,
                "type_distribution": type_dist,
            }
        )

    @action(detail=False, methods=["get"])
    def heritage_distribution(self, request):
        """
        获取遗产数据分布统计
        GET /api/stats/heritage_distribution/
        """
        # 1. 状态分布
        status_data = (
            Heritage.objects.values("status")
            .annotate(value=Count("heritageId"))
            .order_by("-value")
        )
        # 将数据库值转换为可读标签
        # HeritageStatus 是在 models.py 定义的 TextChoices
        # 注意：这里需要通过 Heritage.Status 访问不到（因为模型中没定义 Status 内部类，而是引用的外部 HeritageStatus）
        # 正确做法是直接使用 models.py 中的枚举类
        status_map = dict(HeritageStatus.choices)
        status_dist = [
            {
                "name": status_map.get(item["status"], item["status"]),
                "value": item["value"],
            }
            for item in status_data
        ]

        # 2. 保护等级分布
        level_data = (
            Heritage.objects.values("protectionLevel")
            .annotate(value=Count("heritageId"))
            .order_by("-value")
        )
        level_dist = [
            {"name": item["protectionLevel"] or "未分级", "value": item["value"]}
            for item in level_data
        ]

        # 3. 类型分布
        type_data = (
            Heritage.objects.values("heritageType")
            .annotate(value=Count("heritageId"))
            .order_by("-value")
        )
        type_dist = [
            {
                "name": dict(HeritageType.choices).get(
                    item["heritageType"], item["heritageType"]
                ),
                "value": item["value"],
            }
            for item in type_data
        ]

        return Response(
            {
                "status_dist": status_dist,
                "level_dist": level_dist,
                "type_dist": type_dist,
            }
        )
