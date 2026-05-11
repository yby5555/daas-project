# E:\daas-project 文件夹说明

> 说明时间：2026-04-28  
> 目标：帮助你快速理解当前项目目录结构，方便后续按这个框架重写新接口。

---

## 1. 项目根目录下的文件夹

### `.git`
- Git 版本控制目录。
- 保存提交历史、分支、索引等信息。
- 日常开发不要手动修改里面的文件。

### `.idea`
- JetBrains/PyCharm 的工程配置目录。
- 保存本地 IDE 设置、解释器、项目视图等。
- 一般不是业务代码。

### `.omx`
- oh-my-codex / OMX 运行时目录。
- 存放状态、日志、计划、会话信息。
- 对业务接口本身不是核心目录。

### `.venv`
- Python 虚拟环境目录。
- 放项目本地安装的 Python 解释器和依赖包。
- 运行服务时如果走本地虚拟环境，会依赖这里。

### `apps`
- **项目核心后端代码目录**。
- Flask 应用、接口、逻辑、数据模型、配置、数据源封装基本都在这里。
- 你后续写新接口，主要会在这个目录下改。

### `docs`
- 项目说明文档目录。
- 目前放了启动说明、目录说明、运行 bat 等文档。

### `logs`
- 服务运行日志目录。
- 启动后产生的日志通常会写到这里。

### `node_modules`
- Node.js 依赖目录。
- 当前项目里主要是前端工具链/Playwright 相关依赖，不是 Flask 主业务代码。

### `scripts`
- 脚本目录。
- 主要放数据处理、导入导出、增量处理等辅助脚本。

### `tests`
- 测试目录。
- 放单元测试、验证脚本、测试说明文档。

---

## 2. `apps` 目录下每个文件夹的作用

### `apps/api`
- 对外 API 蓝图目录。
- 一般用于注册公开接口。
- 当前内容较少，更多历史接口在 `api_internal`。

### `apps/api_internal`
- 内部接口蓝图目录。
- 原来大部分业务接口都从这里注册。
- 我已经按你的要求把历史业务蓝图注册停用了，后续可以在这里接着挂全新的接口。

### `apps/async_task`
- 异步任务目录。
- 主要和 Celery、消息处理、后台任务有关。

### `apps/configs`
- 配置目录。
- 包含服务端口、Mongo、Redis、ES、第三方配置等。
- 新接口如果要接数据库、改端口、改本地运行参数，通常都要看这里。

### `apps/constants`
- 常量目录。
- 放错误码、分页限制、通用常量等。

### `apps/datasource`
- 数据源封装目录。
- 对 Mongo、ES 等底层连接做统一封装。
- 如果你后面要接新数据库或改连接方式，这里很关键。

### `apps/extensions`
- Flask 扩展目录。
- 放日志、请求处理、响应封装、错误处理等通用扩展能力。

### `apps/external`
- 外部服务/外部能力封装目录。
- 通常用于封装对外部系统的调用。

### `apps/increment`
- 增量处理逻辑目录。
- 用于处理增量数据同步、消息消费等逻辑。

### `apps/logic`
- **业务逻辑目录**。
- 接口层拿到参数后，通常会调用这里的逻辑函数。
- 你以后写新接口时，建议把业务处理放到这里，不要全堆在路由函数里。

### `apps/model`
- **数据模型目录**。
- 主要是 Mongo/ES 等模型定义。
- 如果一个新接口要查询某个集合，通常会先在这里建对应模型类。

### `apps/pkg`
- 项目内置包目录。
- 放一些本地 wheel 包或特殊依赖资源。

### `apps/third_party`
- 第三方服务适配目录。
- 放与外部供应商/第三方平台相关的封装代码。

### `apps/utils`
- 工具函数目录。
- 放通用方法，比如时间处理、加解密、ID 转换、分页工具等。

### `apps/__pycache__`
- Python 编译缓存目录。
- 自动生成，不是手写业务代码。

---

## 3. `apps/api_internal` 里的业务子目录说明

这些目录原来各自对应一类历史业务接口，现在注册已经停用：

### `apps/api_internal/agricultural`
- 农业相关内部接口。

### `apps/api_internal/automobile`
- 汽车相关内部接口。

### `apps/api_internal/auto_mcp`
- auto_mcp 相关内部接口。

### `apps/api_internal/culture_tourism`
- 文旅相关内部接口。

### `apps/api_internal/enterprise`
- 企业相关内部接口。

### `apps/api_internal/enterprise_search`
- 企业检索/高级检索接口。

### `apps/api_internal/estate`
- 地产相关内部接口。

### `apps/api_internal/industrial_merchants`
- 产业商户/产业画像类接口。

### `apps/api_internal/listed_enterprise`
- 上市企业相关接口。

### `apps/api_internal/macro_statistics`
- 宏观统计类接口。

### `apps/api_internal/medical`
- 医疗相关接口。

### `apps/api_internal/news`
- 新闻资讯接口。

### `apps/api_internal/new_retail`
- 新零售相关接口。

### `apps/api_internal/website`
- 网站/IP 等相关接口。

---

## 4. `apps/logic` 里的业务子目录说明

这些目录和 `api_internal` 基本一一对应，负责真正的业务处理：

- `agricultural`：农业逻辑
- `automobile`：汽车逻辑
- `auto_mcp`：自动 MCP 逻辑
- `culture_tourism`：文旅逻辑
- `enterprise`：企业逻辑
- `enterprise_search`：企业搜索逻辑
- `estate`：地产逻辑
- `industrial_merchants`：产业商户逻辑
- `listed_enterprise`：上市企业逻辑
- `macro_statistics`：宏观统计逻辑
- `medical`：医疗逻辑
- `new_retail`：新零售逻辑
- `website`：网站类逻辑
- `__pycache__`：缓存目录

---

## 5. `apps/model` 里的业务子目录说明

这些目录主要放数据模型定义：

- `agricultural`：农业数据模型
- `automobile`：汽车数据模型
- `culture_tourism`：文旅数据模型
- `enterprise`：企业数据模型
- `estate`：地产数据模型
- `increment`：增量消息/任务模型
- `industrial_merchants`：产业商户数据模型
- `listed_enterprise`：上市企业数据模型
- `macro_statistics`：宏观统计数据模型
- `medical`：医疗数据模型
- `news`：新闻数据模型
- `new_retail`：新零售数据模型
- `website`：网站数据模型
- `__pycache__`：缓存目录

---

## 6. `scripts` 目录说明

### `scripts/data_processor`
- 数据处理脚本目录。
- 通常用于批处理、清洗、导入、转换。

其下子目录：
- `agricultural`：农业数据处理脚本
- `automobile`：汽车数据处理脚本
- `culture_tourism`：文旅数据处理脚本
- `hospital`：医院相关数据处理脚本
- `medical_info`：医疗资料处理脚本
- `news`：新闻数据处理脚本
- `__pycache__`：缓存目录

### `scripts/increment`
- 增量处理脚本目录。

### `scripts/__pycache__`
- Python 缓存目录。

---

## 7. `tests` 目录说明

### `tests/__pycache__`
- Python 测试缓存目录。

另外 `tests` 根下的文件主要是：
- 测试脚本
- 验证报告
- 测试总结文档

---

## 8. 你后续如果要“全新写接口”，建议重点关注这些目录

### 最常用的 5 个目录

1. `apps/api_internal`
   - 写路由入口

2. `apps/logic`
   - 写业务逻辑

3. `apps/model`
   - 写数据模型

4. `apps/datasource`
   - 配数据库连接

5. `apps/configs`
   - 配本地运行参数

---

## 9. 当前项目状态说明

为了方便你后续做“新公司新接口”开发，我已经：

- 停用了 `apps/api_internal` 里的历史业务蓝图注册
- 保留了框架结构，方便你继续在这个项目里加新接口
- 当前项目里没有额外启用新的业务接口代码，后续可以按你的新需求继续新增

---

## 10. 如果你要继续重构，下一步建议

我可以继续帮你做下面几件事中的任意一个：

1. 生成一个**最小可用的新接口模板**
2. 把 `apps/api_internal` 改造成只保留 `health`、`demo` 两个最小接口
3. 再写一份“**新接口开发规范.md**”
4. 按你接下来发的需求文档，直接开始落新接口
