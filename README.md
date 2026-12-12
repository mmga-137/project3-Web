# 小项目三 · 纸间博客

用 Django 完成练习 19-1 Blog 和 19-5 Protected Blog。访客可以阅读全部文章，注册登录后可以发帖，作者可以编辑自己的文章。首页按发布时间从早到晚排列，时间相同则按文章 ID 排序。

## 开始运行

本机验证环境为 Windows 11、Python 3.13.12、Django 5.2.20 和 SQLite 3.50.4。在项目根目录执行以下命令。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver
```

打开 [首页](http://127.0.0.1:8000/) 或 [管理后台](http://127.0.0.1:8000/admin/)。用超级用户登录后台，进入「博文」，添加两条包含标题和正文的记录。后台会把作者设为当前账户。回到首页即可看到两条记录。接着在前台注册普通账户，试写一篇文章并通过文章旁的「编辑」保存修改。

数据库由迁移生成，示例文章可按上面的步骤重建。截图记录了本机实际创建的文章。当前开发目录的演示数据库已创建超级用户 `blog_admin`。如需登录，在该目录使用虚拟环境的 Python 执行 `manage.py changepassword blog_admin` 设置密码。

开发服务的主机名单只包含本机地址。可通过环境变量 `BLOG_SECRET_KEY` 设置固定密钥，默认每次启动生成新密钥，旧会话需要重新登录。

## 代码结构

| 路径 | 用途 |
| --- | --- |
| `Blog/` | Django 项目设置、登录注销、后台和应用路由 |
| `blogs/models.py` | `BlogPost` 模型和发布时间顺序 |
| `blogs/forms.py` | 发帖与编辑共用的模型表单 |
| `blogs/views.py` | 公开列表、注册、发帖及作者权限检查 |
| `blogs/admin.py` | 后台博文管理 |
| `blogs/templates/`、`blogs/static/` | 页面、错误提示和样式 |
| `blogs/migrations/` | 创建博文表所用的迁移 |
| `blogs/tests.py` | 认证、权限、排序、表单及后台测试 |
| `evidence/` | 页面截图、浏览器和 Django 验证记录 |

发帖时，服务器从 `request.user` 设置作者。编辑时，视图先根据文章 ID 取出对象，再比较作者和当前用户。对别人的文章会在处理表单前返回 403，后台列表也限定为当前作者的文章。表单只接受标题和正文，登录会话和 CSRF 校验使用 Django 内置功能。

## 验证

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py test
```

10 项自动测试通过。在 Chromium 中另外验证了管理后台发帖、游客浏览、注册登录、作者发布和编辑，以及非作者编辑请求返回 403。查看 [Django 测试](evidence/django-tests.txt) 和 [浏览器检查](evidence/browser-check.json)。

[公开首页](evidence/home-guest.png) · [管理后台](evidence/admin-posts.png) · [手机首页](evidence/home-mobile.png)
