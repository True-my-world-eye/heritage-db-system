from rest_framework.permissions import BasePermission, SAFE_METHODS

class IsAdminUser(BasePermission):
    """
    权限检查：仅允许管理员 (admin) 访问
    """

    def has_permission(self, request, view):
        # request.user.is_authenticated 检查是否已登录
        # request.user.userRole == "admin" 检查业务角色是否为管理员
        return bool(request.user and request.user.is_authenticated and request.user.userRole == "admin")


class IsInheritorUser(BasePermission):
    """
    权限检查：仅允许传承人 (inheritor) 或管理员访问
    """

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and (request.user.userRole == "inheritor" or request.user.userRole == "admin")
        )


class IsAdminOrReadOnly(BasePermission):
    """
    权限检查：
    - 管理员：可执行所有操作 (GET, POST, PUT, DELETE)
    - 其他人：仅允许只读操作 (GET, HEAD, OPTIONS)
    """

    def has_permission(self, request, view):
        # SAFE_METHODS 包括 GET, HEAD, OPTIONS
        if request.method in SAFE_METHODS:
            return True
        return bool(request.user and request.user.is_authenticated and request.user.userRole == "admin")


class IsOwnerOrReadOnly(BasePermission):
    """
    对象级权限检查：
    - 对象的所有者 (user字段匹配)：可执行修改/删除操作
    - 管理员：可执行所有操作
    - 其他人：仅允许只读操作
    
    注意：此权限类需要在 ViewSet 中结合 get_object() 使用
    """

    def has_object_permission(self, request, view, obj):
        # 允许只读请求
        if request.method in SAFE_METHODS:
            return True

        # 检查是否登录
        if not request.user.is_authenticated:
            return False

        # 管理员有全部权限
        if request.user.userRole == "admin":
            return True

        # 检查对象是否有 'user' 属性（如 Interaction, Inheritor 模型）
        if hasattr(obj, 'user'):
            return obj.user == request.user
        
        # 检查对象是否有 'createBy' 属性（如 Heritage 模型）
        if hasattr(obj, 'createBy'):
            return obj.createBy == request.user
            
        return False
