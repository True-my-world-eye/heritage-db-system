import oss2
import uuid
import os
from django.conf import settings

class OSSUploader:
    """
    阿里云 OSS 文件上传工具类
    封装了 Bucket 初始化、文件上传、URL 生成等逻辑。
    """

    def __init__(self):
        """
        初始化 OSS 客户端
        配置项从 django.conf.settings 中读取
        """
        # 认证信息
        auth = oss2.Auth(settings.OSS_ACCESS_KEY_ID, settings.OSS_ACCESS_KEY_SECRET)
        
        # 初始化 Bucket 对象
        # endpoint: OSS 服务的访问域名（如 oss-cn-hangzhou.aliyuncs.com）
        # bucket_name: 存储空间名称
        self.bucket = oss2.Bucket(auth, settings.OSS_ENDPOINT, settings.OSS_BUCKET_NAME)
        
        # 基础 URL，用于后续拼接文件访问地址
        self.base_url = f"https://{settings.OSS_BUCKET_NAME}.{settings.OSS_ENDPOINT}"

    def upload_file(self, file_obj, prefix="uploads"):
        """
        上传文件到 OSS
        
        :param file_obj: Django 的 UploadedFile 对象 (request.FILES['file'])
        :param prefix: 存储路径前缀 (如 'avatars', 'heritages')
        :return: 文件的完整访问 URL
        """
        # 生成唯一文件名，防止重名覆盖
        # 格式: prefix/uuid.ext (例如: avatars/a1b2c3d4.jpg)
        ext = os.path.splitext(file_obj.name)[1]
        filename = f"{prefix}/{uuid.uuid4().hex}{ext}"

        # 执行上传
        # put_object 接受 bytes 或 file-like object
        self.bucket.put_object(filename, file_obj)

        # 拼接并返回完整 URL
        return f"{self.base_url}/{filename}"
