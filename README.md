# 波派AI的代码审查网站

一个基于Web的自动化代码审查工具，使用Claude AI对Git仓库的最新提交进行智能代码审查。

## 功能特点

- 🚀 自动克隆Git仓库并切换到指定分支
- 🤖 使用Claude AI进行智能代码审查
- 📊 实时显示审查进度和计时
- 📝 Markdown格式的审查报告，支持代码高亮
- 💾 支持下载审查报告
- 🎨 简洁大方的用户界面
- 📋 完善的日志记录

## 技术栈

**前端：**
- HTML5 + CSS3 + JavaScript
- marked.js（Markdown渲染）
- highlight.js（代码高亮）

**后端：**
- Python 3.8+
- Flask 2.x
- subprocess（系统命令执行）

## 环境要求

- Python 3.8 或更高版本
- Git 2.0 或更高版本
- Claude CLI 工具（已安装并配置）
- 足够的磁盘空间用于临时代码存储

## 安装步骤

### 1. 克隆项目

```bash
git clone <repository-url>
cd code-review-web
```

### 2. 安装Python依赖

```bash
pip install -r backend/requirements.txt
```

### 3. 验证Claude CLI

确保Claude CLI已正确安装：
[Claude CLI安装与代码审查agent安装教程](https://blog.csdn.net/ya_shy/article/details/157249155?spm=1001.2014.3001.5502)

```bash
# Linux/Mac
claude --version

# Windows
claude --version
```

## 使用说明

### 启动开发服务器

```bash
python backend/app.py
```

服务器将在 `http://localhost:5000` 启动。

### 使用Web界面

1. 在浏览器中打开 `http://localhost:5000`
2. 输入Git仓库URL（例如：`https://github.com/hsshuai-Yashy/code-review-web.git`）
3. 输入分支名（例如：`master`）
4. 点击"开始审查"按钮
5. 等待审查完成（界面会显示实时计时）
6. 查看审查报告
7. 可选：下载审查报告的Markdown文件

**注意：** 本系统为演示项目，同一时间只支持一个审查任务。如果有其他用户正在使用，请等待几分钟后重试。

## 项目结构

```
code-review-web/
├── backend/                    # 后端代码
│   ├── app.py                 # Flask应用主文件
│   ├── config.py              # 配置文件
│   ├── git_handler.py         # Git操作模块
│   ├── claude_handler.py      # Claude执行模块
│   ├── task_manager.py        # 任务管理模块
│   ├── temp_manager.py        # 临时文件管理模块
│   ├── logger.py              # 日志配置
│   └── requirements.txt       # Python依赖
├── frontend/                   # 前端代码
│   ├── index.html             # 主页面
│   ├── style.css              # 样式文件
│   └── app.js                 # 前端逻辑
├── temp_repos/                # 临时代码目录（自动创建）
├── logs/                      # 日志目录
│   └── code_review.log        # 日志文件
├── .gitignore                 # Git忽略文件
└── README.md                  # 项目说明
```

## API接口

### 1. 开始审查
- **端点：** `POST /api/review`
- **请求体：**
  ```json
  {
    "repo_url": "https://github.com/hsshuai-Yashy/code-review-web.git",
    "branch": "master"
  }
  ```

### 2. 查询状态
- **端点：** `GET /api/status`
- **返回：** 当前任务状态和执行时间

### 3. 获取结果
- **端点：** `GET /api/result`
- **返回：** 审查报告的Markdown内容

### 4. 下载文件
- **端点：** `GET /api/download`
- **返回：** 审查报告文件下载

## 配置说明

主要配置项在 `backend/config.py` 中：

```python
# 服务器配置
HOST = '0.0.0.0'
PORT = 5000

# 临时目录配置
TEMP_BASE_DIR = './temp_repos'

# Claude命令配置
CLAUDE_COMMAND = 'claude --agent commit-review --permission-mode acceptEdits -p "请审查最新的提交"'

# 超时配置
GIT_CLONE_TIMEOUT = 300
CLAUDE_TIMEOUT = 600
```

## 生产环境部署

### 使用Gunicorn

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 backend.app:app
```

### 使用uWSGI

```bash
pip install uwsgi
uwsgi --http 0.0.0.0:5000 --wsgi-file backend/app.py --callable app
```

## 日志说明

日志文件位置：`logs/code_review.log`

日志包含以下信息：
- 请求时间和任务ID
- Git操作步骤（克隆、切换分支）
- Claude命令执行
- 错误信息和堆栈跟踪
- 临时文件清理记录

## 故障排查

### 问题：Claude命令执行失败
- 检查Claude CLI是否正确安装
- 验证命令行可以直接执行 `claude --version`
- 查看日志文件获取详细错误信息

### 问题：Git克隆失败
- 检查仓库URL是否正确
- 确认网络连接正常
- 验证仓库是公开的（不支持私有仓库）
- 注意：完整克隆需要较长时间，请耐心等待

### 问题：分支切换失败
- 确认分支名是否正确
- 检查分支是否存在于远程仓库

### 问题：临时目录未清理
- 手动删除 `temp_repos/` 目录
- 重启服务器会自动清理旧目录

### 问题：代码审查行数不准确
- ✅ 已修复（v1.2.0）
- 现在使用 `git init` + `git fetch` 方式获取完整历史
- Claude可以正确对比commit差异
- 详见 `GIT_FIX_SUMMARY.md`

## 限制说明

- **单任务模式**：同一时间只能处理一个审查任务（演示项目限制）
- **仅支持公开Git仓库**：不支持认证（不支持私有仓库）
- **不保存历史记录**：一次性处理，审查完成后需要及时下载报告
- **依赖Claude CLI工具**：需要预先安装并配置

## 开发说明

### 运行测试

```bash
# 运行所有测试
python -m pytest

# 运行特定模块测试
python -m pytest backend/test_git_handler.py
```

### 代码风格

项目遵循PEP 8代码规范。

## 许可证

MIT License

## 贡献

欢迎提交Issue和Pull Request！

## 联系方式

如有问题，请通过以下方式联系：
- 提交Issue
- 发送邮件

---

**波派AI的代码审查网站** - 让代码审查更简单、更智能！

## 更新日志

- **v1.2.0**: 修复代码审查行数不准确的问题，使用 `git init` + `git fetch` 方式获取完整历史
- **v1.1.0**: 添加日志记录功能，改进错误处理
- **v1.0.0**: 初始版本发布
