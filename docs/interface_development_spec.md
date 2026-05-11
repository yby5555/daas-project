# 接口开发规范

> 适用范围：`E:\daas-project`  
> 目标：后续新增接口时，统一按当前项目已有风格开发，避免每次都临时设计结构。

---

## 1. 总原则

### 1.1 优先复用，禁止重复造轮子

新增接口前先判断：

- 是否已有同业务域目录
- 是否已有可复用的数据源连接
- 是否已有统一配置文件
- 是否已有公共基础模型
- 是否已有错误码风格和返回风格

**不要因为新增一个接口，就新建一套 config / datasource。**

---

## 2. 标准目录结构

以“veo 接口 + task_service 连接”为例：

```text
apps/
  api_internal/
    veo/
      __init__.py
      task.py
      xxx.py

  logic/
    veo/
      task.py
      xxx.py
      errors.py

  model/
    veo/
      base.py
      task_record.py
      xxx.py

  datasource/
    task_service_mongo.py
    task_service_queue.py

  configs/
    task_service_config.py
    task_service_config.yaml
    task_service_config.example.yaml
```

---

## 3. 各层职责

### 3.1 `apps/api_internal/<domain>/`

只负责：

- 定义蓝图
- 收参
- 调 logic
- 返回 HTTP 响应

不要在这里写：

- 大量参数校验
- 数据库查询细节
- 队列推送细节
- 复杂业务分支

---

### 3.2 `apps/logic/<domain>/`

只负责：

- 业务参数校验
- 查询条件拼装
- 调 model / datasource
- 整理结果结构
- 返回 `(code, error, result, req_info)` 风格

如果一个业务域有统一错误码，建议：

- 建 `apps/logic/<domain>/errors.py`

---

### 3.3 `apps/model/<domain>/`

只负责：

- 每个 collection 一个模型文件
- 定义 `COL_NAME`
- 定义 `Field`
- 必要时定义 `create_indexes`

规范：

- **一个表一个模型文件**
- 不要把多个 collection 混在一个文件里，除非它们强耦合且非常轻量

---

### 3.4 `apps/datasource/`

只负责：

- 连接复用
- 外部数据源客户端初始化

例如：

- `task_service_mongo.py`
- `task_service_queue.py`

这里是**连接资源级别共享文件**，不是接口级别文件。

---

### 3.5 `apps/configs/`

只负责：

- 某业务域的数据库/缓存/队列连接参数

规范：

- 一套共享连接一个配置文件
- 命名要按“资源职责”而不是按“接口目录名”
- 例如：
  - `task_service_config.yaml`
  - `task_service_config.py`

只要后续接口仍共用同一套连接，就直接复用。

---

## 4. 什么时候新建 / 什么时候复用

## 4.1 以下文件通常“每个业务域只建一次”

例如当前任务服务：

- `apps/configs/task_service_config.py`
- `apps/configs/task_service_config.yaml`
- `apps/configs/task_service_config.example.yaml`
- `apps/datasource/task_service_mongo.py`
- `apps/datasource/task_service_queue.py`
- `apps/model/veo/base.py`

### 这些文件后续应该：

- 继续复用
- 只在连接变更时修改
- 不要每新增一个接口再复制一套

---

## 4.2 以下文件通常“按接口 / 按 collection 新增”

- `apps/api_internal/veo/xxx.py`
- `apps/logic/veo/xxx.py`
- `apps/model/veo/xxx.py`

也就是：

- **新增路由** → 新增 api 文件
- **新增业务逻辑** → 新增 logic 文件
- **新增 collection** → 新增 model 文件

---

## 5. 蓝图规范

### 5.1 为什么必须用蓝图

当前项目就是按 Flask Blueprint 管理接口。

蓝图的作用是：

- 让每个业务域独立组织接口
- 统一挂到总蓝图下面
- 路径层次清晰
- 后续维护方便

### 5.2 推荐写法

#### 业务域总蓝图

`apps/api_internal/veo/__init__.py`

```python
from flask import Blueprint

veo_api = Blueprint('veo', __name__, url_prefix='/daas/veo')

from . import task
veo_api.register_blueprint(task.api)
```

#### 子模块蓝图

`apps/api_internal/veo/task.py`

```python
api = Blueprint('task', __name__, url_prefix='/task')
```

---

## 6. 路由规范

### internal_api 风格

当前项目新增内部接口，默认应走：

```text
/internal_api/daas/<domain>/<module>/<action>
```

例如：

```text
/internal_api/daas/veo/task/create
/internal_api/daas/veo/task/status
```

不要新起一套与项目现有风格冲突的 `/api/v1/...`，除非明确要求走公开 API 体系。

---

## 7. 鉴权规范

### 默认规则

如果当前业务域沿用项目现有 internal 接口风格，优先复用：

- `apps.logic.permission.sign_auth`

### 不要做的事

- 不要随便新写一套鉴权装饰器
- 不要同一类 internal_api 同时混用多种签名风格

只有在**现有签名机制完全不适用**时，才新建专用鉴权逻辑。

---

## 8. 返回结构规范

如果是沿用当前项目 internal_api 风格，优先统一为：

### 成功

```json
{
  "code": 200,
  "message": "success",
  "data": {}
}
```

### 失败

```json
{
  "code": 10001,
  "message": "参数错误",
  "data": null
}
```

### 注意

接口层统一返回格式；  
logic 层统一返回：

```python
(code, error, result, req_info)
```

---

## 9. model 规范

### 9.1 一个表一个文件

例如：

- `task_record.py`
- `task_result.py`
- `task_callback_log.py`

### 9.2 字段定义方式

推荐：

```python
class TaskRecord(VeoBase):
    COL_NAME = 'task_records'

    class Field:
        _id = '_id'
        prompt = 'prompt'
```

### 9.3 base 复用

如果是同一套共享连接下复用同一个 Mongo：

- 建一个 `base.py`
- 其他 model 都继承这个 base

不要每个 model 自己重新建连接。

---

## 10. 新增接口的标准步骤

以后新增一个接口，建议按这个顺序：

1. 先判断是不是已有业务域
2. 复用该业务域的：
   - config
   - datasource
   - base model
3. 新建 model（如果涉及新表）
4. 新建 logic
5. 新建 api route
6. 注册到业务域蓝图
7. 写开发文档
8. 写测试
9. 做联调验证

---

## 11. 共享连接文件的复用规则

当前项目已经有：

- `apps/configs/task_service_config.py`
- `apps/configs/task_service_config.yaml`
- `apps/configs/task_service_config.example.yaml`
- `apps/datasource/task_service_mongo.py`
- `apps/datasource/task_service_queue.py`
- `apps/model/veo/base.py`

所以以后只要新接口仍然共用同一套任务服务 Mongo / Redis：

### 直接复用这些文件

不要重复再建：

- `task_service_mongo_2.py`
- `task_service_queue_2.py`
- `task_service_config_2.yaml`

### 通常只新增

- `apps/api_internal/veo/xxx.py`
- `apps/logic/veo/xxx.py`
- `apps/model/veo/xxx.py`

---

## 12. 例外情况

只有在下面情况，才允许新增新的 datasource / config：

1. 接入了新的业务域
2. 接入了新的数据库实例
3. 接入了新的 Redis 集群
4. 新接口依赖完全不同的中间件

否则默认复用原来的。
