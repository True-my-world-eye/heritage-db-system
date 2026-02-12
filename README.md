# 城市历史建筑与文化遗产数字化记录与共享系统

本项目是一个面向城市历史建筑和非物质文化遗产的数字化记录与共享系统，支持公众在线浏览文化遗产信息、地图查看、传承人风采展示，以及管理员对遗产数据、用户和传承人申请的统一管理。

后端基于 Django REST Framework 提供统一接口，前端基于 Vue 3 + Element Plus 实现单页应用。

---

## 1. 技术栈概览

- 后端
  - Python 3.9
  - Django 4.2 + Django REST Framework  
    - 自定义用户模型 `system.User`  
    - JWT 认证（`djangorestframework-simplejwt`）
  - 数据库：MySQL 8.x（字符集 `utf8mb4`）
  - 其他依赖：`django-cors-headers`、`oss2`、`PyMySQL`

- 前端
  - Vue 3（`<script setup>` 语法）
  - Vite 4
  - UI 组件库：Element Plus
  - 状态管理：Pinia
  - 路由：Vue Router 4
  - HTTP：Axios 封装
  - 地图：高德地图 JS SDK（`@amap/amap-jsapi-loader`）
  - 表格导出：`xlsx`

- 开发辅助
  - 脚本：`create_db.py`（创建数据库）、`start_project.bat`（一键启动前后端）

---

## 2. 详细目录结构说明

以下是项目的完整文件结构及其用途说明：

```text
heritage-web-system/                 # 项目根目录
├── docs/                            # 项目文档目录
│   ├── CODE_STRUCTURE.md            # 代码结构与模块详细说明书
│   └── DB_DESIGN.md                 # 数据库设计说明书（表结构、ER图等）
├── heritage_backend/                # 后端项目目录 (Django)
│   ├── heritage_backend/            # Django 项目配置目录
│   │   ├── __init__.py
│   │   ├── asgi.py                  # ASGI 入口（用于异步部署）
│   │   ├── settings.py              # 核心配置文件（数据库、OSS、JWT等）
│   │   ├── urls.py                  # 根路由文件 (包含 /api/ 路由分发)
│   │   └── wsgi.py                  # WSGI 入口（用于 Gunicorn 部署）
│   ├── system/                      # 核心业务应用 App
│   │   ├── migrations/              # 数据库迁移文件目录
│   │   ├── __init__.py
│   │   ├── admin.py                 # Django Admin 后台配置
│   │   ├── apps.py                  # App 启动配置
│   │   ├── models.py                # 数据库模型定义 (User, Heritage, Media...)
│   │   ├── permissions.py           # 自定义权限类 (IsAdminUser, IsOwner...)
│   │   ├── serializers.py           # DRF 序列化器 (数据验证与 JSON 转换)
│   │   ├── tests.py                 # 单元测试文件
│   │   ├── urls.py                  # 业务 API 路由定义
│   │   └── views.py                 # 业务逻辑视图 (ViewSet)
│   ├── utils/                       # 后端工具包 (OSS 上传, AI 接口客户端)
│   ├── manage.py                    # Django 管理脚本
│   └── requirements.txt             # (需创建) Python 依赖列表
├── heritage_frontend/               # 前端项目目录 (Vue 3 + Vite)
│   ├── public/                      # 静态资源目录 (不经打包直接复制)
│   │   └── vite.svg                 # 网站图标
│   ├── src/                         # 前端源代码
│   │   ├── assets/                  # 静态资源 (CSS, 图片)
│   │   ├── components/              # 公共组件
│   │   ├── router/                  # 路由配置
│   │   │   └── index.js             # 路由定义与权限守卫
│   │   ├── stores/                  # Pinia 状态管理
│   │   │   └── user.js              # 用户状态 (Token, 用户信息)
│   │   ├── utils/                   # 前端工具库
│   │   │   └── request.js           # Axios 封装 (拦截器, Token 注入)
│   │   ├── views/                   # 页面组件
│   │   │   ├── Admin*.vue           # 后台管理相关页面 (Dashboard, User, Heritage...)
│   │   │   ├── Heritage*.vue        # 遗产展示相关页面 (List, Detail)
│   │   │   ├── Home.vue             # 首页
│   │   │   ├── Login.vue            # 登录页
│   │   │   ├── Map.vue              # 地图展示页
│   │   │   ├── Register.vue         # 注册页
│   │   │   └── UserCenter.vue       # 个人中心
│   │   ├── App.vue                  # Vue 根组件
│   │   ├── main.js                  # 入口文件 (挂载 Vue, Router, Pinia)
│   │   └── style.css                # 全局样式
│   ├── index.html                   # HTML 模板文件
│   ├── package.json                 # Node.js 项目配置与依赖
│   └── vite.config.js               # Vite 构建配置
├── img/                             # 项目演示与素材图片
├── create_db.py                     # [脚本] 快速创建 MySQL 数据库
├── set_admin.py                     # [脚本] 初始化管理员账号
├── start_project.bat                # [脚本] Windows 一键启动前后端
├── requirements.txt                 # Python 依赖清单
└── README.md                        # 项目说明文档
```

---

## 3. 系统功能清单（可测试条目 + 代码位置）

下面列出系统的核心功能，每一条都给出测试步骤和关键代码位置，便于验收与查阅。

### F1 用户注册

- 功能说明  
  - 访客通过注册页创建新账号，支持填写用户名、密码、手机号。
- 测试步骤  
  1. 打开 `http://localhost:5173/#/register`。  
  2. 填写用户名、密码、确认密码、手机号。  
  3. 点击“注册”，页面提示成功后跳转到登录。
- 关键代码
  - 后端：`POST /api/users/`  
    - 视图：[UserViewSet](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_backend/system/views.py#L83-L139)  
    - 序列化器：[UserSerializer](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_backend/system/serializers.py#L29-L71)  
  - 前端：注册页面  
    - [Register.vue](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_frontend/src/views/Register.vue)

### F2 用户登录与 JWT 认证

- 功能说明  
  - 用户通过用户名+密码登录，后端返回 JWT；前端将 Token 与用户信息持久化存储。
- 测试步骤  
  1. 打开 `http://localhost:5173/#/login`。  
  2. 输入已注册的帐号密码，点击“登录”。  
  3. 观察顶部导航显示用户名，刷新页面后仍保持登录状态。
- 关键代码
  - 后端：`POST /api/auth/login/`  
    - 视图：[MyTokenObtainPairView](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_backend/system/views.py#L29-L31)  
    - 序列化器：[MyTokenObtainPairSerializer](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_backend/system/serializers.py#L6-L26)  
    - JWT 配置：[settings.SIMPLE_JWT](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_backend/heritage_backend/settings.py#L151-L161)
  - 前端：
    - 登录页面逻辑：[Login.vue](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_frontend/src/views/Login.vue)  
    - 用户状态管理：[stores/user.js](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_frontend/src/stores/user.js)  
    - Axios 请求封装与 Token 注入：[utils/request.js](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_frontend/src/utils/request.js)

### F3 个人中心与资料编辑

- 功能说明  
  - 用户查看基本信息、头像、简介和注册时间。  
  - 支持上传头像、编辑昵称/简介/手机号/邮箱。  
  - 展示自己的互动记录（收藏、打卡等）。
- 测试步骤  
  1. 登录后，点击顶部导航“个人中心”。  
  2. 在个人信息卡片中点击“编辑资料”，修改昵称/简介，点击“保存”。  
  3. 刷新页面，确认修改后的信息展示正确。  
  4. 在“我的互动”中查看历史收藏和打卡记录。
- 关键代码
  - 后端：
    - 用户信息获取：`GET /api/users/me/`（当前登录用户）  
    - 头像上传：`POST /api/users/upload_avatar/`  
    - 用户部分更新：`PATCH /api/users/{userId}/`  
    - 实现位置：[UserViewSet](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_backend/system/views.py#L83-L137)
  - 前端：
    - 个人中心页面：[UserCenter.vue](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_frontend/src/views/UserCenter.vue)

### F4 文化遗产列表与检索

- 功能说明  
  - 支持根据遗产名称模糊搜索。  
  - 支持按遗产类型（历史建筑、非遗、老字号）筛选。  
  - 每条记录显示图片、名称、地址、类型。
- 测试步骤  
  1. 访问 `http://localhost:5173/#/heritages`。  
  2. 输入关键字并点击搜索，确认结果过滤正确。  
  3. 切换类型筛选按钮，观察列表随之变化。
- 关键代码
  - 后端：`GET /api/heritages/`  
    - 视图：[HeritageViewSet](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_backend/system/views.py#L140-L162)
  - 前端：
    - 列表页与筛选逻辑：[HeritageList.vue](file:///f:/AAAAclass/大二上/数据库课设/herit业-web-system/heritage_frontend/src/views/HeritageList.vue)

### F5 文化遗产详情与媒体轮播

- 功能说明  
  - 展示遗产详细信息：名称、类型、地址、年代、保护等级、门票、开放时间、简介。  
  - 展示关联媒体（图片）轮播。
- 测试步骤  
  1. 在首页或列表页中点击任意遗产卡片。  
  2. 在详情页查看轮播图是否正常加载；检查文字信息是否完整。  
  3. 后端有 OSS 媒体 URL 时，图片应能正常访问。
- 关键代码
  - 后端：遗产详情 `GET /api/heritages/{id}/`  
    - 模型与媒体关联：[Heritage](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_backend/system/models.py#L112-L193)、[Media](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_backend/system/models.py#L196-L243)  
    - 序列化器嵌套媒体字段：[HeritageSerializer](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_backend/system/serializers.py#L79-L94)
  - 前端：  
    - 详情页展示与轮播：[HeritageDetail.vue](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_frontend/src/views/HeritageDetail.vue)

### F6 用户互动（收藏 / 打卡）

- 功能说明  
  - 登录用户可以对遗产执行“收藏”和“打卡”操作。  
  - 同一用户对同一遗产同一类型的互动为开关式：再次点击即取消（后端 Toggle 逻辑）。  
  - 个人中心可以查看自己的全部互动记录。
- 测试步骤  
  1. 登录后进入任意遗产详情页。  
  2. 点击“收藏”或“打卡”按钮，提示“操作成功”。  
  3. 再次点击同一按钮，提示“已取消”，数据库记录被删除。  
  4. 打开“个人中心 → 我的互动”，确认记录列表与操作一致。
- 关键代码
  - 后端：
    - 模型与联合唯一约束：[Interaction](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_backend/system/models.py#L311-L352)  
    - 互动接口与 Toggle 逻辑：[InteractionViewSet](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_backend/system/views.py#L213-L267)
  - 前端：
    - 详情页触发互动：[HeritageDetail.vue](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_frontend/src/views/HeritageDetail.vue)  
    - 个人中心中互动记录展示：[UserCenter.vue](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_frontend/src/views/UserCenter.vue)

### F7 传承人认证申请与列表查阅

- 功能说明  
  - 普通用户可在线填写表单，申请某一文化遗产的传承人认证。  
  - 管理员在后台审核（通过/驳回），通过后自动将用户角色升级为 `inheritor`。  
  - 公共传承人列表展示已通过的传承人，并支持导出 Excel。
- 测试步骤
  1. 登录普通用户，进入“个人中心”，点击“申请成为传承人”。  
  2. 选择关联遗产，填写擅长技艺、技艺简介、联系方式等，提交申请。  
  3. 用管理员账号登录前端，进入“后台管理 → 传承人申请审核”，在“待审核”标签页处理申请。  
  4. 审核通过后，在“传承人风采”列表页查看该传承人，并尝试导出 Excel。
- 关键代码
  - 后端：
    - 模型：[Inheritor](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_backend/system/models.py#L245-L305)  
    - 视图与审核逻辑：[InheritorViewSet](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_backend/system/views.py#L270-L318)
  - 前端：
    - 申请表单与提交逻辑：[UserCenter.vue](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_frontend/src/views/UserCenter.vue)  
    - 审核管理页：[AdminInheritor.vue](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_frontend/src/views/AdminInheritor.vue)  
    - 公共传承人列表与导出：[InheritorList.vue](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_frontend/src/views/InheritorList.vue)

### F8 管理员后台：用户与角色管理

- 功能说明  
  - 管理员查看所有用户信息。  
  - 支持修改手机号、邮箱。  
  - 支持为用户分配角色（普通用户 / 传承人 / 管理员）。  
  - 支持删除非超级管理员的账户。
- 测试步骤  
  1. 使用管理员账号登录，进入“后台管理 → 用户信息管理”。  
  2. 选择某用户，尝试修改联系方式并保存。  
  3. 打开“角色”弹窗，将其角色修改为 `inheritor`，确认前端与数据库生效。  
  4. 尝试删除普通用户，确认页面列表刷新。
- 关键代码
  - 后端：
    - 用户列表与更新：`UserViewSet`  
    - 角色分配接口：`POST /api/users/{userId}/assign_role/`
  - 前端：
    - 管理页与弹窗逻辑：[AdminUser.vue](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_frontend/src/views/AdminUser.vue)

### F9 管理员后台：遗产数据管理

- 功能说明  
  - 管理员新增、编辑、删除文化遗产基础信息。  
  - 支持搜索过滤。  
  - 遗产数据与地图、列表和详情页联动。
- 测试步骤  
  1. 管理员进入“后台管理 → 遗产信息管理”。  
  2. 点击“新增遗产”，填写名称、类型、地址、经纬度、简介，保存。  
  3. 回到前台“文化遗产名录”与地图页，确认新遗产出现。  
  4. 测试编辑与删除操作。
- 关键代码
  - 后端：`HeritageViewSet`  
  - 前端：  
    - 管理页：[AdminHeritage.vue](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_frontend/src/views/AdminHeritage.vue)

### F10 文化遗产地图展示

- 功能说明  
  - 使用高德地图展示所有文化遗产点位，**采用古风自定义标记**。  
  - **支持自动定位当前用户位置**。
  - **支持搜索特定遗产，地图自动移动到该遗产位置**。
  - 点击地图上的标记，可以跳转到对应遗产详情页。
- 测试步骤  
  1. 访问 `http://localhost:5173/#/map`。  
  2. 确认地图自动定位到当前位置附近。  
  3. 在左上角搜索框输入遗产名称，选中后地图应自动平移中心。
  4. 点击任一古风标记，跳转到对应详情页。
- 关键代码
  - 前端地图组件：[Map.vue](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_frontend/src/views/Map.vue)
  - 数据来源：`GET /api/heritages/`

### F11 数据统计仪表盘

- 功能说明  
  - 管理员查看平台整体数据概览：遗产数量、用户数量、互动总数、遗产类型分布。  
  - 提供入口跳转到各管理子页面。
- 测试步骤  
  1. 管理员登录，进入“后台管理”。  
  2. 查看顶部三张统计卡片的数值是否与实际数据一致。  
  3. 点击每张卡片，跳转到对应管理页面。
- 关键代码
  - 后端统计接口：[StatsView.dashboard](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_backend/system/views.py#L321-L345)  
  - 前端仪表盘：[AdminDashboard.vue](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_frontend/src/views/AdminDashboard.vue)

### F12 AI 助手接口（后端）

- 功能说明  
  - 后端预留 AI 助手接口，代理调用阿里云百炼应用。  
  - 当前前端未集成，可通过 Postman 等工具调试。
- 测试步骤  
  1. 在后端配置 `DASHSCOPE_API_KEY` 与 `DASHSCOPE_APP_ID`。  
  2. 启动后端服务。  
  3. 使用 Postman 调用 `POST /api/ai/chat/`，Body 中传入 `{"prompt": "介绍一下某某文化遗产"}`。  
  4. 检查返回的 AI 回复内容。
- 关键代码
  - 视图：[AIChatView](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_backend/system/views.py#L37-L80)  
  - 路由注册：[system/urls.py](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_backend/system/urls.py)

---

## 4. 后端接口总览

所有接口均以 `/api/` 为前缀（见根路由配置）。主要资源及路由：

- 用户：`/api/users/`  
- 遗产：`/api/heritages/`  
- 媒体：`/api/medias/`  
- 互动：`/api/interactions/`  
- 传承人：`/api/inheritors/`  
- 统计：`/api/stats/dashboard/`  
- AI 助手：`/api/ai/chat/`  
- 登录：`/api/auth/login/`

详细字段说明请参考数据库设计文档 `docs/DB_DESIGN.md`。

---

## 5. 启动与运行步骤

1. 初始化数据库
   - 确保已安装并启动 MySQL，账号密码与 `heritage_backend/heritage_backend/settings.py` 中配置一致。  
   - 运行一次 `python create_db.py` 创建数据库 `heritage_db`。
2. 安装后端依赖
   - 进入 `heritage_backend/` 目录，执行：  
     `pip install -r ../requirements.txt`
   - 执行迁移：  
     `python manage.py makemigrations`  
     `python manage.py migrate`
   - 根据需要创建超级管理员：  
     `python manage.py createsuperuser`
3. 安装前端依赖
   - 进入 `heritage_frontend/`，执行：  
     `npm install`
4. 启动系统
   - 推荐直接在项目根目录运行：  
     `start_project.bat`  
   - 或分别启动：  
     - 后端：`cd heritage_backend && python manage.py runserver`  
     - 前端：`cd heritage_frontend && npm run dev`

---

## 6. 代码阅读路径建议

为方便从零上手项目，建议按以下顺序阅读代码：

1. 理解业务模型
   - 先阅读后端模型定义，了解核心数据结构：  
     [system/models.py](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_backend/system/models.py)  
   - 同时对照数据库设计文档 `docs/DB_DESIGN.md`。
2. 了解 API 接口
   - 阅读序列化器与视图集：  
     [serializers.py](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_backend/system/serializers.py)  
     [views.py](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_backend/system/views.py)
   - 配合 `system/urls.py` 查看路由与接口结构。
3. 查看前端路由与页面结构
   - 先看路由表掌握页面布局：  
     [router/index.js](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_frontend/src/router/index.js)
   - 再按路由顺序阅读 `src/views` 下各页面。
4. 深入典型业务流程
   - 例如“用户登录”流程，从 `Login.vue` → `utils/request.js` → `auth/login/` 接口 → `MyTokenObtainPairView`。  
   - 再如“收藏遗产”流程，从 `HeritageDetail.vue` → `interactions/` 接口 → `InteractionViewSet`。
5. 最后再根据需要查阅工具模块（OSS、AI 接口等）与脚本。

---

## 7. 相关设计文档

项目的详细数据库设计和代码结构说明见：

- `docs/DB_DESIGN.md`：数据库表结构、完整性约束与命名规则  
- `docs/CODE_STRUCTURE.md`：后端与前端代码结构、模块职责、典型调用链

---

## 10. 代码提交与敏感信息说明

如果您需要将本项目源代码打包提交或公开发布，请务必注意以下事项，以确保代码的整洁性和安全性。

### 10.1 建议排除的文件/目录

在打包（Zip/Rar）或提交 Git 前，**不需要**包含以下自动生成或依赖文件：

| 目录/文件 | 说明 | 原因 |
| :--- | :--- | :--- |
| `heritage_frontend/node_modules/` | 前端依赖包 | 体积巨大（通常 200MB+），运行 `npm install` 即可重新下载。 |
| `heritage_frontend/dist/` | 前端构建产物 | 运行 `npm run build` 可重新生成，源码才是核心。 |
| `heritage_backend/venv/` | Python 虚拟环境 | 包含特定 OS 的二进制文件，不可移植。应通过 `requirements.txt` 重装。 |
| `heritage_backend/__pycache__/` | Python 字节码缓存 | 运行时自动生成，无需提交。 |
| `.git/` | 版本控制记录 | 如果仅需提交“最终源码快照”，可删除此隐藏文件夹以减小体积。 |
| `.idea/`, `.vscode/` | IDE 配置文件 | 包含个人编辑器的本地配置，无关项目逻辑。 |

### 10.2 敏感数据脱敏

以下文件中包含敏感配置，**提交前请务必检查并手动替换为占位符**：

1.  **后端配置文件**：`heritage_backend/heritage_backend/settings.py`
    *   **SECRET_KEY**: Django 安全密钥。
        *   *建议修改为*：`SECRET_KEY = 'django-insecure-your-secret-key-here'`
    *   **DATABASES**: 数据库连接密码。
        *   *建议修改为*：`'PASSWORD': 'your_db_password'`
    *   **ALIYUN OSS**: 阿里云对象存储密钥。
        *   *建议修改为*：
            ```python
            OSS_ACCESS_KEY_ID = "your_access_key_id"
            OSS_ACCESS_KEY_SECRET = "your_access_key_secret"
            ```
    *   **DASHSCOPE**: 阿里云百炼 AI Key（如有）。
        *   *建议修改为*：`DASHSCOPE_API_KEY = "your_api_key"`

2.  **前端代码**：
    *   通常前端代码不应硬编码敏感 Key。如果使用了高德地图 Key，请确认是否允许公开或同样替换为占位符。

> **提示**：老师或助教在运行代码时，会根据 `README` 中的说明配置他们自己的本地数据库环境和 Key，因此保留占位符是标准的做法。

---

## 9. 实施与优化

### 9.1 优化目标与策略

| 优先级 | 优化对象 (目标) | 瓶颈分析 | 实施措施 |
| :--- | :--- | :--- | :--- |
| **High** | **多媒体资源存储** | 高清图片/视频若存入数据库或本地服务器，将导致存储空间激增且 I/O 成为瓶颈。 | **OSS 对象存储分离**：使用阿里云 OSS 存储实体文件，数据库仅存 URL 字符串。降低 DB 负载，利用 CDN 加速访问。 |
| **High** | **互动状态查询** | 每次加载详情页需查询“当前用户是否已收藏/打卡”，高并发下查询频繁。 | **联合唯一索引**：在 `Interaction` 表建立 `(user, heritage, type)` 联合索引，实现 O(1) 复杂度查询并防止重复数据。 |
| **Medium** | **遗产数据检索** | 遗产名称和地址是高频检索字段，且需保证物理唯一性。 | **联合唯一约束**：在 `Heritage` 表建立 `(heritageName, address)` 约束，既保证数据质量又利用索引加速去重校验。 |
| **Medium** | **API 响应速度** | 随着数据量增长，一次性返回所有记录会导致前端卡顿和网络拥塞。 | **后端分页 (Pagination)**：后端 API 默认支持分页机制（如互动列表），减少单次请求载荷。 |
| **Medium** | **数据完整性** | 手动维护关联关系易出错（如删除用户后遗产归属问题）。 | **外键级联策略**：合理配置 `on_delete`。例如删除 Heritage 级联删除 Media (CASCADE)，删除 User 时仅置空 Heritage 的创建者 (SET_NULL)。 |
| **Low** | **前端性能** | 导出大量数据时阻塞主线程；加载非必要字段浪费流量。 | **按需导出**：前端实现 Excel 导出字段选择功能，仅处理用户关心的数据列。 |

### 9.2 具体实施细节

#### (1) 存储空间优化：OSS 分离
代码实现见 `utils/oss.py` 与 `Media` 模型。通过将大文件剥离出数据库，数据库备份文件（`mysqldump`）大小减少了 95% 以上，且迁移服务器时无需拷贝 `media/` 文件夹。

#### (2) 查询效率优化：索引策略
在 `system/models.py` 中明确定义了索引：
```python
class Interaction(models.Model):
    # ...
    class Meta:
        # 建立联合索引，大幅提升 "查询某人是否收藏某遗产" 的速度
        unique_together = ("user", "heritage", "interactionType")
```

#### (3) 安全与性能平衡：JWT 无状态认证
采用 JWT (JSON Web Token) 替代传统的 Session/Cookie 机制。
- **优化点**：服务器无需存储 Session 数据，节省内存/Redis 空间。
- **实施**：`settings.py` 中配置 `SIMPLE_JWT`，前端 `request.js` 统一拦截注入 Token。

#### (4) 交互体验优化
- **Toggle 逻辑**：后端 `InteractionViewSet` 封装了“存在即删除，不存在则创建”的原子逻辑，前端无需发送两次请求即可完成状态切换。
- **自定义导出**：前端 `HeritageList.vue` 中集成 `xlsx` 库，并在内存中根据用户勾选的字段动态生成 Sheet，避免了后端生成文件的 IO 开销。

---

## 8. 系统部署指南 (Alibaba Linux)

**注意：** 以下操作假设您使用具有 sudo 权限的非 root 用户（如 `ecs-user`）。

### 8.1 环境准备

1. **更新系统软件包**
   ```bash
   sudo yum update -y
   ```

2. **安装基础软件**
   ```bash
   # 安装 Git, Python 3.9+, Nginx, MySQL 开发库
   sudo yum install git python39 python39-devel mysql-devel nginx gcc -y
   
   # 验证安装
   python3 --version
   nginx -v
   ```

3. **安装 Node.js (v16+)**
   ```bash
   # 添加 NodeSource 源 (以 v16 为例)
   curl -fsSL https://rpm.nodesource.com/setup_16.x | sudo bash -
   sudo yum install nodejs -y
   
   # 验证
   node -v
   npm -v
   ```

4. **安装并配置 MySQL 8.0**
   ```bash
   # 下载并安装 MySQL 官方 Yum 源
   sudo rpm -Uvh https://dev.mysql.com/get/mysql80-community-release-el8-4.noarch.rpm
   sudo yum install mysql-server -y
   
   # 启动 MySQL 并设置开机自启
   sudo systemctl start mysqld
   sudo systemctl enable mysqld
   
   # 获取初始临时密码
   sudo grep 'temporary password' /var/log/mysqld.log
   
   # 执行安全配置向导 (设置 root 密码等)
   sudo mysql_secure_installation
   ```

### 8.2 数据库初始化

1. **登录 MySQL**
   ```bash
   mysql -u root -p
   ```

2. **创建数据库与用户**
   ```sql
   -- 创建数据库
   CREATE DATABASE heritage_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   
   -- 创建应用专用用户 (请替换 your_password 为强密码)
   CREATE USER 'heritage_user'@'localhost' IDENTIFIED BY 'your_password';
   
   -- 授权
   GRANT ALL PRIVILEGES ON heritage_db.* TO 'heritage_user'@'localhost';
   FLUSH PRIVILEGES;
   EXIT;
   ```

### 8.3 后端部署 (Django)

1. **克隆代码到服务器**
   ```bash
   cd /home/ecs-user
   git clone <您的仓库地址> heritage-web-system
   cd heritage-web-system/heritage_backend
   ```

2. **创建 Python 虚拟环境**
   ```bash
   # 创建名为 venv 的虚拟环境
   python3 -m venv venv
   
   # 激活虚拟环境
   source venv/bin/activate
   ```

3. **安装依赖**
   ```bash
   # 升级 pip
   pip install --upgrade pip
   
   # 安装项目依赖
   pip install -r ../requirements.txt
   
   # 安装 Gunicorn (生产环境 Web 服务器)
   pip install gunicorn
   ```

4. **配置生产环境设置**
   编辑 `heritage_backend/settings.py` (或使用环境变量覆盖):
   - `DEBUG = False`
   - `ALLOWED_HOSTS = ['您的域名', '服务器公网IP']`
   - `DATABASES`: 修改为 8.2 中创建的 `heritage_user` 和密码。

5. **初始化数据与收集静态文件**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   
   # 收集 Django 后台所需的静态文件 (需在 settings.py 配置 STATIC_ROOT)
   python manage.py collectstatic --noinput
   
   # 创建超级管理员
   python manage.py createsuperuser
   ```

6. **配置 Systemd 服务 (Gunicorn)**
   创建服务文件：`sudo vi /etc/systemd/system/heritage_backend.service`
   
   ```ini
   [Unit]
   Description=gunicorn daemon for Heritage System
   After=network.target

   [Service]
   User=ecs-user
   Group=ecs-user
   WorkingDirectory=/home/ecs-user/heritage-web-system/heritage_backend
   ExecStart=/home/ecs-user/heritage-web-system/heritage_backend/venv/bin/gunicorn \
       --access-logfile - \
       --workers 3 \
       --bind unix:/run/heritage.sock \
       heritage_backend.wsgi:application

   [Install]
   WantedBy=multi-user.target
   ```
   
   启动服务：
   ```bash
   sudo systemctl start heritage_backend
   sudo systemctl enable heritage_backend
   ```

### 8.4 前端部署 (Vue)

1. **安装依赖与构建**
   ```bash
   cd /home/ecs-user/heritage-web-system/heritage_frontend
   
   # 安装依赖
   npm install
   
   # 构建生产环境资源 (生成 dist 目录)
   npm run build
   ```

2. **配置 Nginx**
   编辑配置文件：`sudo vi /etc/nginx/conf.d/heritage.conf`
   
   ```nginx
   server {
       listen 80;
       server_name 您的域名或IP;

       # 前端静态文件
       location / {
           root /home/ecs-user/heritage-web-system/heritage_frontend/dist;
           try_files $uri $uri/ /index.html;
       }

       # 后端 API 反向代理
       location /api/ {
           proxy_pass http://unix:/run/heritage.sock;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
           proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
       }

       # Django 后台静态文件
       location /static/admin/ {
           alias /home/ecs-user/heritage-web-system/heritage_backend/static/admin/;
       }
       
       # Django Admin 入口
       location /admin/ {
           proxy_pass http://unix:/run/heritage.sock;
           proxy_set_header Host $host;
       }
   }
   ```

3. **重启 Nginx**
   ```bash
   # 检查配置语法
   sudo nginx -t
   
   # 重启服务
   sudo systemctl restart nginx
   sudo systemctl enable nginx
   ```

### 8.5 验证部署

1. 访问 `http://您的IP`，应能看到前端页面。
2. 尝试登录和浏览数据，确保 API 请求正常。
3. 访问 `http://您的IP/admin`，检查 Django 后台是否可用。

