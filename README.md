# Project 3 个人博客（Django）

按《项目三- Web开发-个人博客作业要求.pptx》实现的个人博客：首页介绍作者并按日期列出全部博文，访客无需登录即可阅读，登录用户可发文，只有文章作者能修改自己的文章。项目包为 `Blog`，应用为 `blogs`，模型为 `BlogPost`，遵循《项目三- Web开发-Django.pptx》的文件、路由与表单约定。

## 1. 环境与依赖

| 项目 | 值 |
| --- | --- |
| Python | 3.10 至 3.13（Django 5.2 官方支持范围） |
| Django | 5.2 系列，见 `requirements.txt`（`Django~=5.2.0`） |
| 数据库 | SQLite，`Blog/settings.py` 中 `db.sqlite3`（迁移时自动创建） |
| 已验证组合 | Django 5.2.20 / Python 3.13；Django 6.1.4 / Python 3.14 |
| 其他依赖 | 由 pip 自动安装 `asgiref`、`sqlparse`、`tzdata` |

课程课件参考第 36 页使用 `Django~=5.2.0`，因此 `requirements.txt` 固定 5.2 系列。代码使用的都是 5.2 与 6.1 兼容的 API，若本机已有 Django 6.x 虚拟环境，同样可以直接运行。

## 2. 从零启动

以下命令在仓库根目录（即含 `manage.py` 的目录）执行。

Windows PowerShell：

```
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m django --version
```

Windows Git Bash 或 macOS / Linux：

```
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m django --version
```

生成表结构并启动：

```
python manage.py makemigrations blogs
python manage.py migrate
python manage.py runserver
```

浏览器打开 `http://127.0.0.1:8000/`。`db.sqlite3` 已被 `.gitignore` 忽略，不会提交到仓库。

自检命令：

```
python manage.py check
python manage.py test blogs
```

## 3. 页面与路由

| 动作 | 路径 | 允许谁 | 页面行为 |
| --- | --- | --- | --- |
| 浏览首页 | `/` | 任何人 | 作者介绍 + 按日期列出全部文章标题与日期 |
| 阅读全文 | `/posts/<pk>/` | 任何人 | 显示该文章标题、日期、作者与正文 |
| 新增文章 | `/posts/new/` | 已登录用户 | 空表单，保存后新增一条记录并把 owner 设为当前用户 |
| 编辑文章 | `/posts/<pk>/edit/` | 该文章作者 | 载入原值，保存后更新同一条记录 |
| 登录 / 退出 | `/accounts/login/`、`/accounts/logout/` | 任何人 | Django 内置账号视图 |
| 管理后台 | `/admin/` | 超级用户 | 录入文章、账号 |

`Blog/urls.py` 把请求分发给 `blogs/urls.py`，并把账号路由挂在 `accounts/` 下；应用命名空间为 `blogs`，路由名依次为 `home`、`detail`、`new_post`、`edit_post`。

## 4. 权限与响应

| 访问者 | 尝试的动作 | 结果 |
| --- | --- | --- |
| 访客 | 打开首页并读文章 | 全部文章公开，200 |
| 访客 | 新增或编辑文章 | 302 跳转登录页并带 `?next=` |
| 作者本人（已登录） | 发文后修改标题 | 302 跳回文章页，同一条记录显示新标题 |
| 其他已登录账号 | 编辑他人文章 | 403，原文不变 |

`blogs/views.py` 的 `edit_post` 先执行 `if post.owner != request.user: raise PermissionDenied`，再处理 GET / POST 表单；详情页的「Edit post」按钮也只在 `user == post.owner` 时显示，页面提示与服务端判断一致。`PostForm` 只接受 `title` 与 `text`，空标题会被 `form.is_valid()` 拒绝并重新显示带错误的表单，数据库原值不变。

## 5. 文件地图

```
manage.py                             运行命令
requirements.txt                      依赖
README.md                             本文件
Blog/settings.py                      站点设置、作者信息、登录跳转
Blog/urls.py                          分发到 admin / accounts / blogs
blogs/models.py                       BlogPost（title / text / date_added / owner）
blogs/forms.py                        PostForm
blogs/views.py                        home / detail / new_post / edit_post
blogs/urls.py                         应用路由
blogs/admin.py                        注册 BlogPost
blogs/context_processors.py           把作者介绍送入模板
blogs/tests.py                        覆盖全部验收项的自动化测试
blogs/migrations/0001_initial.py      建表迁移
blogs/templates/blogs/base.html       共享导航
blogs/templates/blogs/home.html       首页
blogs/templates/blogs/detail.html     文章正文
blogs/templates/blogs/new_post.html   新增表单
blogs/templates/blogs/edit_post.html  编辑表单
blogs/templates/registration/login.html  登录页
blogs/templates/403.html              权限拒绝提示页
blogs/templates/404.html              文章不存在提示页
blogs/static/blogs/style.css          样式
```

## 6. 首页作者信息

`Blog/settings.py` 底部有两个可改值：`BLOG_AUTHOR_NAME`（姓名或 display name）与 `BLOG_AUTHOR_BIO`（写什么内容）。它们通过 `blogs.context_processors.blog_profile` 出现在首页与站点导航。当前是占位值，交付前请替换为本人信息。`SECRET_KEY` 可用环境变量 `DJANGO_SECRET_KEY` 覆盖；`DEBUG = True` 仅用于本地运行。
