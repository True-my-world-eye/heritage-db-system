# 代码结构与模块说明

本文档从整体架构、后端模块、前端模块以及典型业务流程几方面说明代码结构，方便快速定位功能代码。

---

## 1 整体架构

- 前后端分离
  - 后端：Django + Django REST Framework，提供 RESTful API。  
  - 前端：Vue 3 + Vite 单页应用，通过 Axios 调用后端接口。
- 数据库：MySQL（通过 Django ORM 访问）。  
- 鉴权：JWT（`djangorestframework-simplejwt`）。  
- 对象存储：阿里云 OSS（后端通过工具类上传文件）。  
- 地图服务：高德地图 JS SDK。

整体项目结构：

- 后端代码根目录：`heritage_backend/`  
- 前端代码根目录：`heritage_frontend/`

---

## 2 后端代码结构

根目录：`heritage_backend/`

### 2.1 项目配置层

- `heritage_backend/settings.py`  
  - 数据库配置 `DATABASES`  
  - 自定义用户模型 `AUTH_USER_MODEL = "system.User"`  
  - REST Framework 及 JWT 配置 `REST_FRAMEWORK`、`SIMPLE_JWT`  
  - CORS 设置、时区、本地化等。
- `heritage_backend/urls.py`  
  - 将 `/api/` 前缀映射到 `system.urls`。  
  - 保留 Django Admin 后台入口 `/admin/`。

### 2.2 业务应用 `system`

目录：`heritage_backend/system/`

- `models.py`  
  - 枚举类型：`UserRole`、`HeritageType`、`HeritageStatus`、`AuditStatus`、`InteractionType`。  
  - 核心模型：
    - `User`：自定义用户表，使用 UUID 主键 `userId`，扩展手机号、头像、昵称、简介等。  
      [User](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_backend/system/models.py#L45-L110)
    - `Heritage`：文化遗产表，包含名称、地址、经纬度、类型、保护等级等。  
    - `Media`：媒体资源表，存储遗产图片/视频的 OSS URL。  
      [Media](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_backend/system/models.py#L196-L243)
    - `Inheritor`：传承人申请表，记录技艺、联系方式、传承故事、审核状态等。  
      [Inheritor](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_backend/system/models.py#L245-L305)
    - `Interaction`：用户互动表，记录收藏、评论、打卡等行为。  
      [Interaction](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_backend/system/models.py#L311-L352)
- `serializers.py`  
  - `MyTokenObtainPairSerializer`：扩展登录返回的用户信息。  
  - `UserSerializer`：用户注册和资料更新。  
  - `HeritageSerializer`：遗产序列化，包含嵌套 `medias` 字段。  
  - `MediaSerializer`、`InteractionSerializer`、`InheritorSerializer`：对应各自模型的数据传输对象。
- `views.py`  
  - `MyTokenObtainPairView`：登录接口。  
  - `UserViewSet`：用户注册、获取当前用户信息、头像上传、角色分配等。  
  - `HeritageViewSet`：遗产增删改查和按类型筛选。  
  - `MediaViewSet`：媒体上传到 OSS 并记录到数据库。  
  - `InteractionViewSet`：互动 Toggle 逻辑和“我的互动”列表。  
  - `InheritorViewSet`：传承人申请提交与管理员审核。  
  - `StatsView`：数据统计仪表盘接口。  
  - `AIChatView`：AI 助手接口，代理调用阿里云百炼。  
  对应文件：  
  [views.py](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_backend/system/views.py)
- `permissions.py`  
  - `IsAdminUser`：管理员权限。  
  - `IsAdminOrReadOnly`：管理员读写，其他用户只读。  
  - `IsOwnerOrReadOnly`：只有资源所有者可修改。  
  应用于各 ViewSet 的 `permission_classes`。
- `urls.py`  
  - 使用 `DefaultRouter` 注册所有 REST 接口：`users`、`heritages`、`medias`、`interactions`、`inheritors`、`stats`、`ai`。  
  [system/urls.py](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_backend/system/urls.py)
- `migrations/`  
  - 按时间顺序记录数据库结构变更，课程设计中可用于展示模型演化过程。

### 2.3 工具模块与脚本

- `create_db.py`  
  - 使用 PyMySQL 连接 MySQL 服务器并创建数据库 `heritage_db`。  
  - 只需在首次部署前运行一次。
- `set_admin.py`  
  - 用于初始化管理员账号、为用户分配管理员角色等。

其他常用命令集中在：  
`start_project.bat`（一键启动后端和前端）。

---

## 3 前端代码结构

根目录：`heritage_frontend/`

### 3.1 启动与全局配置

- `package.json`  
  - 定义开发脚本 `npm run dev`、`npm run build` 等及依赖。  
  - 依赖包括 `vue`、`vue-router`、`pinia`、`element-plus`、`axios`、`xlsx` 等。
- `vite.config.js`  
  - Vite 项目构建配置。
- `src/main.js`  
  - 创建 Vue 应用实例，挂载 Router 和 Pinia。  
  [main.js](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_frontend/src/main.js)
- `src/App.vue`  
  - 顶层组件，主要渲染 `<router-view>`。

### 3.2 路由与状态管理

- `src/router/index.js`  
  - 使用 `createRouter` 定义前端路由。  
  - 嵌套路由以 `Layout.vue` 作为公共布局，包含首页、地图、列表、详情、个人中心和后台管理。  
  - 在 `beforeEach` 中实现登录与管理员权限校验。  
  [router/index.js](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_frontend/src/router/index.js)
- `src/stores/user.js`  
  - 使用 Pinia 定义用户状态 Store。  
  - 持久化存储 Token 和用户信息到 LocalStorage。  
  [user.js](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_frontend/src/stores/user.js)

### 3.3 通用工具

- `src/utils/request.js`  
  - Axios 实例封装，统一设置 `baseURL`、超时时间。  
  - 请求拦截器自动附加 JWT Token。  
  - 响应拦截器统一处理错误并返回 `response.data`。  
  [request.js](file:///f:/AAAAclass/大二上/数据库课设/heritage-web-system/heritage_frontend/src/utils/request.js)

### 3.4 布局与公共 UI

- `src/views/Layout.vue`  
  - 顶部导航栏：包含首页、文化遗产、传承人、地图、个人中心、后台管理入口。  
  - 背景图和内容容器的整体样式控制。  
  - 右上角展示当前登录用户名和退出按钮。

### 3.5 功能页面模块

- 主页与列表
  - `Home.vue`  
    - 首页：轮播图展示、快捷入口跳转、平台数据实时统计（公开）。  
    - 移除了冗余的搜索框与热门推荐列表，聚焦核心导航与数据展示。
  - `HeritageList.vue`  
    - 文化遗产名录，支持搜索、类型过滤。  
    - 支持自定义字段导出 Excel（遗产名称、地址、经纬度等）。
  - `InheritorList.vue`  
    - 传承人列表，支持搜索。
    - 支持自定义字段导出 Excel（传承人信息、技艺、审核时间等）。
- 详情与地图
  - `HeritageDetail.vue`  
    - 遗产详情，媒体轮播以及收藏/打卡按钮（Toggle 逻辑）。  
  - `Map.vue`  
    - 调用高德地图 SDK 显示所有遗产点位。
    - 支持自动定位用户位置、搜索并定位特定遗产、自定义古风 Marker 样式。
- 用户相关
  - `Login.vue` / `Register.vue`  
    - 登录注册表单，与后端登录/注册接口交互。  
  - `UserCenter.vue`  
    - 个人信息展示和编辑。  
    - 头像上传、我的互动记录展示。  
    - 传承人申请表单。
- 管理后台
  - `AdminDashboard.vue`  
    - 显示遗产、用户、互动的统计数据。  
    - 展示待审核的传承人申请列表。  
  - `AdminHeritage.vue`  
    - 遗产信息管理，支持增删改查。  
  - `AdminUser.vue`  
    - 用户列表，支持修改联系方式、分配角色、删除用户。  
  - `AdminInheritor.vue`  
    - 传承人申请管理页，支持审核和编辑关联遗产等信息。

每个页面都采用 `<script setup>` 写法，逻辑集中在同一文件中，利于阅读与修改。

---

## 4 典型业务调用链

### 4.1 用户登录流程

1. 用户在 `Login.vue` 输入用户名密码并点击登录。  
2. 前端通过 `request.post('auth/login/', form)` 调用后端接口。  
3. 后端 `MyTokenObtainPairView` 使用 `MyTokenObtainPairSerializer` 验证账号密码并签发 JWT。  
4. 序列化器在返回数据中附加用户 ID、昵称、角色、头像等信息。  
5. 前端在成功回调中调用 `userStore.setToken()` 与 `userStore.setUserInfo()` 将信息持久化。  
6. 路由守卫根据 `userStore.token` 和 `userStore.userInfo.userRole` 控制访问权限。

### 4.2 收藏/打卡流程

1. 用户在 `HeritageDetail.vue` 页面点击“收藏”或“打卡”按钮。  
2. 前端向 `POST /api/interactions/` 发送 `{ heritage, interactionType }`。  
3. 后端 `InteractionViewSet.create` 检查是否存在同一用户、同一遗产、同一类型的记录：  
   - 存在则删除（取消收藏/打卡）。  
   - 不存在则创建新记录。  
4. 前端根据返回结果提示“操作成功”或“已取消”。  
5. 用户在 `UserCenter.vue` 中通过 `GET /api/interactions/my_interactions/` 查看历史记录。

### 4.3 传承人申请与审核流程

1. 普通用户在 `UserCenter.vue` 中填写申请表单并提交到 `POST /api/inheritors/`。  
2. 后端 `InheritorViewSet.perform_create` 自动关联当前登录用户，并将 `auditStatus` 置为 `pending`。  
3. 管理员在 `AdminInheritor.vue` 通过 `GET /api/inheritors/` 查看所有申请。  
4. 管理员点击“通过/驳回”，前端调用 `POST /api/inheritors/{id}/audit/`。  
5. 后端根据传入状态更新 `auditStatus`，通过时同步将该用户角色设置为 `inheritor`。  
6. 公共传承人列表 `InheritorList.vue` 只展示 `auditStatus = 'passed'` 的记录。

### 4.4 遗产地图展示流程

1. `Map.vue` 组件创建时，通过 `request.get('heritages/')` 获取所有遗产数据。  
2. 使用高德地图 SDK 在地图上创建 Marker，Marker 的经纬度来自 `heritage.longitude/latitude`。  
3. 点 Marker 时，通过 `router.push('/heritage/{id}')` 跳转到详情页。

---

## 5 配置与扩展建议

- 如需切换数据库或部署到服务器，只需修改 `settings.py` 中的 `DATABASES` 配置并重新迁移。  
- 如需扩展互动类型（例如“点赞”），可以：
  1. 在 `InteractionType` 中增加枚举值。  
  2. 调整前端按钮与文案。  
  3. 依旧复用 `InteractionViewSet` 的 Toggle 逻辑。  
- 如需增加新的模块或页面，建议：
  1. 在后端 `system` 中添加模型与视图；  
  2. 在 `system/urls.py` 中注册路由；  
  3. 在前端 `router/index.js` 中注册新路由，并在 `src/views` 下创建对应页面。

通过本说明书可以快速了解项目的结构和模块职责，在查找和修改功能时可结合顶层 `README.md` 和 `docs/DB_DESIGN.md` 一起使用。

