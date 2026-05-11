# veo 任务接口开发说明

## 1. 当前代码结构

- `apps/api_internal/veo/__init__.py`
- `apps/api_internal/veo/task.py`
- `apps/logic/veo/task.py`
- `apps/logic/veo/errors.py`
- `apps/model/veo/base.py`
- `apps/model/veo/task_record.py`
- `apps/datasource/task_service_mongo.py`
- `apps/datasource/task_service_queue.py`
- `apps/configs/task_service_config.py`
- `apps/configs/task_service_config.yaml`

---

## 2. 为什么 datasource / config 不再用 veo_ 前缀

因为这些文件不是某一个 `veo` 接口独占的，而是：

- 一套共享的任务 Mongo 连接
- 一套共享的任务 Redis 队列连接

它们的职责是“描述连接资源”，不是“描述某个业务目录”。

所以命名改成更通用的：

- `task_service_mongo.py`
- `task_service_queue.py`
- `task_service_config.py`
- `task_service_config.yaml`

这样以后即使新增的接口不是 `veo`，只要仍然共用同一套任务库 / 队列，也可以继续复用。

---

## 3. 当前接口路径

- `POST /internal_api/daas/veo/task/create`
- `GET /internal_api/daas/veo/task/status`

---

## 4. 当前复用关系

### 接口层
- `apps/api_internal/veo/task.py`

### 逻辑层
- `apps/logic/veo/task.py`

### 模型层
- `apps/model/veo/task_record.py`

### 通用连接层
- `apps/datasource/task_service_mongo.py`
- `apps/datasource/task_service_queue.py`

### 通用配置层
- `apps/configs/task_service_config.py`
- `apps/configs/task_service_config.yaml`

---

## 5. 以后怎么判断要不要复用

### 可以直接复用的情况

如果后续新接口满足下面条件：

- 还是走同一个任务 Mongo
- 还是走同一个任务 Redis 队列
- 只是新增新的 task 类接口或新的任务相关 collection

那么直接复用：

- `task_service_config.*`
- `task_service_mongo.py`
- `task_service_queue.py`
- `apps/model/veo/base.py`

### 需要新建的情况

只有在下面情况之一，才应该新增新的 datasource / config：

1. 新接口连的是另一套 Mongo
2. 新接口连的是另一套 Redis
3. 连接方式完全不同
4. 这个资源不再是“任务服务”语义，而是另外一套服务语义

---

## 6. 结论

以后不要按：

- `veo_mongo.py`
- `veo_queue.py`
- `veo_config.yaml`

这种“接口目录名驱动”的方式命名连接文件。

应该按“连接资源 / 服务职责”命名，例如：

- `task_service_mongo.py`
- `task_service_queue.py`
- `task_service_config.yaml`

这样更稳定，也更适合后续多个业务接口共享。
