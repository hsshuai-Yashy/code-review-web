# Git 设置和上传指南

## 初始化Git仓库并上传到GitHub

### 1. 初始化本地Git仓库

```bash
cd code-review-web
git init
```

### 2. 添加所有文件到暂存区

```bash
git add .
```

### 3. 查看将要提交的文件（可选）

```bash
git status
```

确认 `logs/` 和 `temp_repos/` 目录中的文件没有被添加。

### 4. 创建首次提交

```bash
git commit -m "Initial commit: 波派AI代码审查网站"
```

### 5. 在GitHub上创建新仓库

1. 访问 https://github.com/new
2. 输入仓库名称，例如：`code-review-web`
3. 选择公开（Public）或私有（Private）
4. **不要**勾选"Initialize this repository with a README"
5. 点击"Create repository"

### 6. 关联远程仓库

将下面的 `YOUR_USERNAME` 替换为你的GitHub用户名，`YOUR_REPO` 替换为仓库名：

```bash
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
```

例如：
```bash
git remote add origin https://github.com/zhangsan/code-review-web.git
```

### 7. 推送到GitHub

```bash
git branch -M main
git push -u origin main
```

### 8. 验证上传

访问你的GitHub仓库页面，确认所有文件已成功上传。

## 后续更新

当你修改代码后，使用以下命令更新：

```bash
# 查看修改的文件
git status

# 添加修改的文件
git add .

# 提交修改
git commit -m "描述你的修改"

# 推送到GitHub
git push
```

## 注意事项

✅ `.gitignore` 已配置，以下内容不会被上传：
- `logs/` - 日志目录
- `temp_repos/` - 临时代码目录
- `__pycache__/` - Python缓存
- `*.pyc` - Python编译文件
- `.env` - 环境变量文件
- IDE配置文件

✅ 保留的目录结构：
- `logs/.gitkeep` - 保留logs目录结构
- `frontend/.gitkeep` - 保留frontend目录结构
- `backend/.gitkeep` - 保留backend目录结构

## 克隆仓库（其他人使用）

其他人可以通过以下命令克隆你的仓库：

```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPO.git
cd YOUR_REPO
pip install -r backend/requirements.txt
python backend/app.py
```

## 常见问题

### Q: 如何删除已经提交的敏感文件？

如果不小心提交了敏感文件，使用以下命令：

```bash
# 从Git历史中删除文件
git rm --cached 文件名

# 提交删除
git commit -m "Remove sensitive file"

# 推送
git push
```

### Q: 如何查看忽略的文件？

```bash
git status --ignored
```

### Q: 如何强制添加被忽略的文件？

```bash
git add -f 文件名
```

但通常不建议这样做。
