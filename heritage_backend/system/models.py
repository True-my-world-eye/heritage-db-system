from django.db import models
from django.contrib.auth.models import AbstractUser
import uuid


def get_uuid():
    """
    生成32位无连字符的UUID字符串，作为数据库主键
    """
    return uuid.uuid4().hex


# -----------------------------------------------------------------------------
# 枚举定义区
# -----------------------------------------------------------------------------

class UserRole(models.TextChoices):
    """
    用户角色枚举
    用于权限控制和业务逻辑区分
    """
    USER = "user", "普通用户"       # 仅具有基本浏览、互动权限
    INHERITOR = "inheritor", "传承人" # 拥有特定遗产项目的展示权限
    ADMIN = "admin", "管理员"       # 拥有系统后台管理权限


class HeritageType(models.TextChoices):
    """
    文化遗产类型枚举
    """
    BUILDING = "building", "历史建筑"       # 如：古建筑、遗址
    INTANGIBLE = "intangible", "非物质文化遗产" # 如：技艺、戏曲
    STORE = "store", "老字号"             # 如：百年老店


class HeritageStatus(models.TextChoices):
    """
    文化遗产状态枚举
    """
    NORMAL = "normal", "正常"
    PROTECTED = "protected", "重点保护"
    DAMAGED = "damaged", "受损"


class AuditStatus(models.TextChoices):
    """
    审核状态枚举
    用于传承人申请流程
    """
    PENDING = "pending", "待审核"
    PASSED = "passed", "已通过"
    REJECTED = "rejected", "已驳回"


class InteractionType(models.TextChoices):
    """
    用户互动类型枚举
    """
    COLLECT = "collect", "收藏"
    CHECKIN = "checkin", "打卡"


# -----------------------------------------------------------------------------
# 数据模型定义区
# -----------------------------------------------------------------------------

class User(AbstractUser):
    """
    用户模型 (User)
    
    继承自 Django 的 AbstractUser，复用了内置的认证体系（密码管理、Session/Token等）。
    在此基础上扩展了业务所需的字段，如手机号、角色、头像等。
    对应数据库表: tb_user
    """

    # 主键：使用32位UUID，避免使用自增ID被遍历
    userId = models.CharField(
        max_length=32,
        primary_key=True,
        default=get_uuid,
        editable=False,
        verbose_name="用户ID",
    )

    # 手机号：作为重要的身份标识，设为唯一索引
    phone = models.CharField(
        max_length=11, blank=True, null=True, unique=True, verbose_name="手机号"
    )

    # 用户角色：默认为普通用户，决定了前端菜单和后端接口的访问权限
    userRole = models.CharField(
        max_length=10,
        choices=UserRole.choices,
        default=UserRole.USER,
        verbose_name="用户角色",
    )

    # 头像URL：存储在阿里云OSS上的文件路径
    userAvatar = models.CharField(
        max_length=255, blank=True, null=True, verbose_name="头像URL"
    )

    # 个人资料：昵称和简介
    nickname = models.CharField(
        max_length=50, null=True, blank=True, verbose_name="昵称"
    )
    bio = models.TextField(
        max_length=500, null=True, blank=True, verbose_name="个人简介"
    )

    # 审计字段
    registerTime = models.DateTimeField(auto_now_add=True, verbose_name="注册时间")
    last_login_ip = models.GenericIPAddressField(
        blank=True, null=True, verbose_name="最后登录IP"
    )

    class Meta:
        db_table = "tb_user"
        verbose_name = "用户"
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.username


class Heritage(models.Model):
    """
    文化遗产模型 (Heritage)
    
    核心业务实体，存储遗产的基础信息、地理位置等。
    对应数据库表: tb_heritage
    """

    heritageId = models.CharField(
        max_length=32,
        primary_key=True,
        default=get_uuid,
        editable=False,
        verbose_name="遗产ID",
    )

    # 基础信息
    heritageName = models.CharField(max_length=50, verbose_name="遗产名称")
    heritageType = models.CharField(
        max_length=20, choices=HeritageType.choices, verbose_name="遗产类型"
    )
    address = models.CharField(max_length=100, verbose_name="地址")
    
    # 简介：使用 TextField 存储较长的文本内容
    introduction = models.TextField(
        max_length=500, blank=True, null=True, verbose_name="简介"
    )

    # 地理位置：高精度经纬度，用于地图展示
    longitude = models.DecimalField(
        max_digits=10, decimal_places=6, verbose_name="经度"
    )
    latitude = models.DecimalField(max_digits=10, decimal_places=6, verbose_name="纬度")

    # 状态与保护等级
    status = models.CharField(
        max_length=10,
        choices=HeritageStatus.choices,
        default=HeritageStatus.NORMAL,
        verbose_name="状态",
    )
    protectionLevel = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        verbose_name="保护等级",
        help_text="如：国家级、省级、市级",
    )

    # 审计字段
    createTime = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    createBy = models.ForeignKey(
        User,
        on_delete=models.SET_NULL, # 用户注销后，保留其创建的遗产数据，仅将创建人置空
        null=True,
        related_name="created_heritages",
        verbose_name="创建人",
    )

    class Meta:
        db_table = "tb_heritage"
        verbose_name = "文化遗产"
        verbose_name_plural = verbose_name
        # 联合唯一约束：防止同一地址下重复录入同名遗产
        unique_together = ("heritageName", "address")

    def __str__(self):
        return self.heritageName


class Media(models.Model):
    """
    媒体资源模型 (Media)
    
    用于存储与遗产关联的图片或视频信息。
    实体文件存储在 OSS，数据库仅保存 URL。
    对应数据库表: tb_media
    """

    class MediaType(models.TextChoices):
        IMAGE = "image", "图片"
        VIDEO = "video", "视频"

    mediaId = models.CharField(
        max_length=32,
        primary_key=True,
        default=get_uuid,
        editable=False,
        verbose_name="媒体ID",
    )
    
    # 关联遗产：级联删除，遗产删除时，其下的媒体资源也一并删除
    heritage = models.ForeignKey(
        Heritage,
        on_delete=models.CASCADE,
        related_name="medias",
        verbose_name="所属遗产",
    )
    
    mediaType = models.CharField(
        max_length=10, choices=MediaType.choices, verbose_name="媒体类型"
    )
    mediaUrl = models.CharField(
        max_length=255, unique=True, verbose_name="媒体URL (OSS)"
    )
    uploadTime = models.DateTimeField(auto_now_add=True, verbose_name="上传时间")
    remark = models.CharField(
        max_length=100, blank=True, null=True, verbose_name="备注"
    )

    # 文件元数据
    fileSize = models.BigIntegerField(default=0, verbose_name="文件大小(Byte)")
    fileFormat = models.CharField(
        max_length=10, blank=True, null=True, verbose_name="文件格式"
    )
    uploader = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, verbose_name="上传者"
    )

    class Meta:
        db_table = "tb_media"
        verbose_name = "媒体资源"
        verbose_name_plural = verbose_name


class Inheritor(models.Model):
    """
    传承人申请模型 (Inheritor)
    
    记录用户申请成为某项非物质文化遗产传承人的详细信息及审核状态。
    对应数据库表: tb_inheritor
    """

    inheritorId = models.CharField(
        max_length=32,
        primary_key=True,
        default=get_uuid,
        editable=False,
        verbose_name="传承人ID",
    )
    
    # 申请人：级联删除，用户注销后，其申请记录一并删除
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="inheritor_applications",
        verbose_name="申请人",
    )
    
    # 关联遗产项目
    heritage = models.ForeignKey(
        Heritage,
        on_delete=models.CASCADE,
        related_name="inheritors",
        verbose_name="所属遗产",
        null=True,
        blank=True,
    )

    # 技艺详情
    skill = models.CharField(max_length=50, verbose_name="擅长技艺")
    skill_intro = models.TextField(
        max_length=500, blank=True, null=True, verbose_name="技艺简介"
    )
    contact = models.CharField(max_length=50, verbose_name="联系方式")
    inheritance_story = models.TextField(
        max_length=1000, blank=True, null=True, verbose_name="传承故事"
    )

    # 资历信息
    experienceYears = models.IntegerField(default=0, verbose_name="从业年限")
    representativeWorks = models.TextField(
        blank=True, null=True, verbose_name="代表作品"
    )

    # 审核流程字段
    auditStatus = models.CharField(
        max_length=20,
        choices=AuditStatus.choices,
        default=AuditStatus.PENDING,
        verbose_name="审核状态",
    )
    auditTime = models.DateTimeField(null=True, blank=True, verbose_name="审核时间")

    class Meta:
        db_table = "tb_inheritor"
        verbose_name = "传承人"
        verbose_name_plural = verbose_name

    def __str__(self):
        return f"{self.user.username} - {self.skill}"


class Interaction(models.Model):
    """
    用户互动模型 (Interaction)
    
    记录用户对遗产的轻量级互动（收藏、打卡）。
    对应数据库表: tb_interaction
    """

    interactionId = models.CharField(
        max_length=32,
        primary_key=True,
        default=get_uuid,
        editable=False,
        verbose_name="互动ID",
    )
    
    # 关联关系
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="interactions", verbose_name="用户"
    )
    heritage = models.ForeignKey(
        Heritage,
        on_delete=models.CASCADE,
        related_name="interactions",
        verbose_name="遗产",
    )
    
    interactionType = models.CharField(
        max_length=10, choices=InteractionType.choices, verbose_name="互动类型"
    )
    interactionTime = models.DateTimeField(auto_now_add=True, verbose_name="互动时间")

    # 扩展字段：记录IP
    ipAddress = models.GenericIPAddressField(
        blank=True, null=True, verbose_name="操作IP"
    )

    class Meta:
        db_table = "tb_interaction"
        verbose_name = "用户互动"
        verbose_name_plural = verbose_name
        # 联合唯一约束：同一用户对同一遗产的同一类型互动只能有一条
        # 例如：用户A不能重复收藏遗产B，重复点击会触发取消收藏逻辑
        unique_together = ("user", "heritage", "interactionType")
