from rest_framework import serializers
from system.models import User, Heritage, Media, Interaction, Inheritor
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer


class MyTokenObtainPairSerializer(TokenObtainPairSerializer):
    """
    自定义 JWT 登录序列化器
    
    默认的 SimpleJWT 接口只返回 access token 和 refresh token。
    我们重写 validate 方法，让它在登录成功后，额外返回用户的详细信息（如 ID、用户名、角色、头像）。
    这样前端在登录后就能立即获取到用户信息，存入 LocalStorage，避免再次调用 /users/me 接口。
    """

    def validate(self, attrs):
        # 1. 调用父类方法完成标准的用户名/密码验证，并生成 Token
        data = super().validate(attrs)

        # 2. 将用户信息添加到返回的 JSON 字典中
        data["userId"] = self.user.userId
        data["username"] = self.user.username
        # 优先返回昵称，如果未设置昵称则返回用户名
        data["nickname"] = self.user.nickname or self.user.username
        data["bio"] = self.user.bio
        data["userRole"] = self.user.userRole
        data["userAvatar"] = self.user.userAvatar
        
        return data


class UserSerializer(serializers.ModelSerializer):
    """
    用户序列化器
    用于 User 模型的 CRUD 操作（注册、查询详情、修改资料）。
    """

    class Meta:
        model = User
        # 显式指定需要序列化的字段
        fields = [
            "userId",
            "username",
            "password", # 仅用于写入（注册时）
            "phone",
            "userRole",
            "userAvatar",
            "email",
            "date_joined",
            "nickname",
            "bio",
        ]
        # password 设为 write_only，确保不会在 API 响应中返回密码哈希值，保障安全
        extra_kwargs = {"password": {"write_only": True}}
        # 指定只读字段，防止前端恶意修改（如 ID、注册时间、角色）
        # 角色修改应通过专门的管理员接口进行
        read_only_fields = ["userId", "date_joined", "userRole"]

    def create(self, validated_data):
        """
        重写创建用户逻辑 (注册)
        
        ModelSerializer 的默认 create 方法直接将数据存入数据库，这会导致密码以明文存储。
        必须重写此方法，使用 set_password() 对密码进行加密哈希。
        """
        password = validated_data.pop("password", None)

        # 如果用户未提供昵称，默认使用用户名作为昵称
        if not validated_data.get("nickname"):
            validated_data["nickname"] = validated_data.get("username")

        # 创建 User 实例但不保存
        user = User(**validated_data)
        
        if password:
            user.set_password(password)  # 加密密码
            
        user.save() # 保存到数据库
        return user


class MediaSerializer(serializers.ModelSerializer):
    """
    媒体资源序列化器
    用于图片/视频的上传和展示。
    """
    class Meta:
        model = Media
        fields = "__all__" # 序列化所有字段


class HeritageSerializer(serializers.ModelSerializer):
    """
    文化遗产序列化器
    """

    # 嵌套序列化：在查询遗产详情时，直接包含关联的媒体列表
    # many=True 表示一对多关系（一个遗产有多个媒体）
    # read_only=True 表示该字段只用于展示，不能通过此接口修改媒体（媒体上传有单独接口）
    medias = MediaSerializer(many=True, read_only=True)

    class Meta:
        model = Heritage
        fields = "__all__"
        # 遗产ID、创建时间、创建人由系统生成，前端不可改
        read_only_fields = ["heritageId", "createTime", "createBy"]


class InteractionSerializer(serializers.ModelSerializer):
    """
    互动记录序列化器 (评论/收藏/打卡)
    """

    # 跨表查询：通过 source 参数指定关联对象的字段
    # 将 user.username 映射为 JSON 中的 user_nickname 字段，方便前端展示
    user_nickname = serializers.CharField(source="user.username", read_only=True)
    user_avatar = serializers.CharField(source="user.userAvatar", read_only=True)

    # 嵌套遗产详情：方便前端在“我的互动”列表中直接展示遗产名称和图片
    heritage = HeritageSerializer(read_only=True)
    
    # 写入专用字段：用于接收前端传来的 heritageId
    # PrimaryKeyRelatedField 会自动验证 ID 是否存在
    heritage_id = serializers.PrimaryKeyRelatedField(
        queryset=Heritage.objects.all(), source="heritage", write_only=True
    )

    class Meta:
        model = Interaction
        fields = "__all__"
        # 互动ID、时间和用户（从 request.user 获取）由后端自动处理
        read_only_fields = ["interactionId", "interactionTime", "user"]


class InheritorSerializer(serializers.ModelSerializer):
    """
    传承人申请序列化器
    """

    # 嵌套显示关联的用户基础信息 (头像、昵称)
    user_info = UserSerializer(source="user", read_only=True)
    
    # 嵌套显示遗产信息
    heritage = HeritageSerializer(read_only=True)
    
    # 写入专用字段：用于接收前端传来的 heritageId
    heritage_id = serializers.PrimaryKeyRelatedField(
        queryset=Heritage.objects.all(), source="heritage", write_only=True
    )

    class Meta:
        model = Inheritor
        fields = "__all__"
        # 审核状态和时间只能由管理员通过审核接口修改，普通接口只读
        # 申请人字段由后端根据当前登录用户自动填充
        read_only_fields = ["inheritorId", "auditStatus", "auditTime", "user"]
