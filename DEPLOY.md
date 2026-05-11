# 项目部署文档 (Deployment Guide)

本项目是一个基于 **Flask** 框架开发的 Python Web 应用。本文档将指导您如何在虚拟机 (Linux/Windows) 上部署该项目。

## 1. 环境准备 (Prerequisites)

在开始部署之前，请确保您的虚拟机满足以下要求：

- **操作系统**: Linux (推荐 Ubuntu/CentOS) 或 Windows Server
- **Python 版本**: Python 3.8+
- **依赖管理工具**: `pip` 和 `pipenv` (推荐)
- **数据库/中间件**:
  - MongoDB (数据存储)
  - Elasticsearch (搜索引擎)
  - Redis (缓存)
  - Nacos (配置中心，可选)
  - RabbitMQ (如果使用了 Celery 异步任务)

## 2. 获取代码 (Get Code)

将项目代码上传至虚拟机或通过 Git 克隆：

```bash
git clone <repository_url>
cd daas-project
```

## 3. 安装依赖 (Install Dependencies)

本项目使用 `Pipenv` 进行依赖管理。

### 方法 A: 使用 Pipenv (推荐)

确保已安装 `pipenv`：
```bash
pip install pipenv
```

在项目根目录下运行：
```bash
# 创建虚拟环境并安装依赖
pipenv install

# 激活虚拟环境
pipenv shell
```

### 方法 B: 使用 pip

如果无法使用 pipenv，可以导出依赖并使用 pip 安装：
```bash
# 如果有 requirements.txt
pip install -r requirements.txt

# 或者根据 Pipfile 安装 (需要自行解析版本)
```
*注：项目中包含 `Pipfile`，建议优先使用 Pipenv。*

## 4. 配置文件 (Configuration)

项目配置位于 `apps/configs/` 目录下。

### 4.1 基础配置

1. 复制示例配置文件：
   ```bash
   cp apps/configs/configs.example.yaml apps/configs/configs.yaml
   ```

2. 编辑 `apps/configs/configs.yaml`：
   - 修改 `server.host` 和 `server.port` (默认 9898)。
   - 修改 `server.debug` 为 `false` (生产环境)。
   - 配置 `server.islocal`：
     - 如果设置为 `true`，将使用本地配置文件。
     - 如果设置为 `false`，将尝试连接 Nacos 配置中心。

### 4.2 集群/服务配置

如果 `server.islocal: true`：
1. 复制集群配置示例：
   ```bash
   cp apps/configs/cluster.configs.example.yaml apps/configs/cluster.configs.yaml
   ```
2. 编辑 `apps/configs/cluster.configs.yaml`，配置数据库连接 (MongoDB, Redis, Elasticsearch 等)。

如果 `server.islocal: false` (使用 Nacos)：
1. 在 `apps/configs/configs.yaml` 中填写 Nacos 的连接信息 (`nacos.addresses`, `nacos.namespace` 等)。
2. 确保 Nacos 中已发布相应的配置 (Data ID 和 Group 需与配置一致)。

### 4.3 加密配置 (AES)

如果项目使用到数据加密功能，需配置 AES 密钥：

1. 复制示例文件：
   ```bash
   cp apps/utils/aes_configs.example.py apps/utils/aes_configs.py
   ```
2. 编辑 `apps/utils/aes_configs.py` 填入正确的 Key 和 IV。

## 5. 启动应用 (Running the Application)

### 5.1 开发/测试模式启动

直接运行 `run.py`：

```bash
python run.py --port 9898
```

### 5.2 生产环境部署 (Production)

建议使用 **Gunicorn** 或 **uWSGI** 作为 WSGI 服务器，并配合 **Supervisor** 或 **Systemd** 进行进程管理。

#### 使用 Gunicorn 启动

1. 安装 gunicorn (如果未安装)：
   ```bash
   pip install gunicorn
   ```

2. 启动命令：
   ```bash
   # -w 4: 4个工作进程
   # -b 0.0.0.0:9898: 绑定地址和端口
   # apps.app:app : 入口模块和实例名
   gunicorn -w 4 -b 0.0.0.0:9898 apps.app:app
   ```
   *注意：由于项目使用了 `gevent`，建议在 Gunicorn 中使用 gevent worker 类：*
   ```bash
   gunicorn -k gevent -w 4 -b 0.0.0.0:9898 apps.app:app
   ```

#### 使用 Supervisor 管理进程 (推荐)

1. 安装 Supervisor：
   ```bash
   sudo apt-get install supervisor  # Ubuntu
   # 或
   yum install supervisor          # CentOS
   ```

2. 创建配置文件 `/etc/supervisor/conf.d/daas_project.conf`：

   ```ini
   [program:daas_project]
   directory=/path/to/daas-project
   command=/path/to/virtualenv/bin/gunicorn -k gevent -w 4 -b 0.0.0.0:9898 apps.app:app
   autostart=true
   autorestart=true
   stderr_logfile=/var/log/daas_project.err.log
   stdout_logfile=/var/log/daas_project.out.log
   user=www-data
   ```

3. 重新加载 Supervisor：
   ```bash
   sudo supervisorctl reread
   sudo supervisorctl update
   sudo supervisorctl start daas_project
   ```

## 6. 异步任务 (Celery)

如果项目使用了 Celery 处理异步任务 (如 `apps/async_task`)，需要单独启动 Celery Worker。

```bash
# 在项目根目录下运行
# 注意：需确保 Redis 服务已启动且配置正确
celery -A apps.async_task.increment_celery.incr_celery_inst worker --loglevel=info
```
建议同样使用 Supervisor 管理 Celery 进程。

## 7. 常见问题 (Troubleshooting)

- **端口冲突**: 确保 9898 端口未被占用。
- **数据库连接失败**: 检查 `cluster.configs.yaml` 或 Nacos 中的数据库配置是否正确，确保防火墙允许连接。
- **缺少依赖**: 运行 `pipenv install` 确保所有依赖已安装。

---
**维护者**: [Your Name/Team]
**更新日期**: 2024-03-09
