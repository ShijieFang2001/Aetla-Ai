# DF-Tactical Hub - 战术伙伴平台

## 项目概述
一个为三角洲部队行动设计的战术伙伴平台，提供精英操作员的安全调度和管理。

## 技术栈
- **后端**: Flask (Python)
- **数据库**: SQLite with SQLAlchemy ORM
- **前端**: HTML/CSS with Tailwind CSS
- **交互性**: JavaScript/AJAX
- **可视化**: Chart.js

## 目录结构
```
DF-Tactical-Hub/
├── main/
│   ├── app.py                 # Flask应用入口点
│   └── portal.html            # 双入口门户界面
├── client/
│   ├── routes.py              # 客户端路由处理器
│   ├── services.py            # 客户端业务逻辑
│   └── templates/             # 客户端模板文件
├── admin/
│   ├── routes.py              # 管理端路由处理器
│   ├── services.py            # 管理端业务逻辑
│   └── templates/             # 管理端模板文件
├── database/
│   ├── models.py              # 数据库模型定义
│   ├── queries.py             # 数据库查询原子操作
│   └── init_db.py             # 数据库初始化脚本
├── static/
│   ├── css/                   # 自定义样式表
│   └── images/                # 静态图片资源
└── README.md                  # 说明文档
```

## 核心架构
- **蓝图分离**: 管理端和客户端之间的完全逻辑解耦
- **时间算法**: 数据库存储96位`0/1`字符串（15分钟/位），前端渲染48槽（30分钟/槽）进度条
- **交互逻辑**: 纯显示和预订指导，无在线支付

## 核心功能
- 操作员调度和可用性跟踪
- 高级过滤和搜索功能
- 实时状态管理
- 财务报告和可视化
- 性能分析
- 收入趋势分析（每日和每小时）
- 中文界面支持

## 数据模型
- **Operator（操作员）**: 存储操作员的基本信息、绩效数据、时间表和状态
- **Order（订单）**: 记录客户与操作员之间的预约订单
- **Review（评价）**: 客户对操作员服务的评价
- **Achievement（成就）**: 操作员在特定会话中的表现数据

## 安装指南
1. 安装依赖包: `pip install -r requirements.txt`
2. 初始化数据库: `python database/init_db.py`
3. 运行应用: `python -m main.app`

## 使用说明
- 访问客户端: `http://localhost:5100/client`
- 访问管理端: `http://localhost:5100/admin`
- 访问战术指挥中心: `http://localhost:5100/client/center`

## API接口
### 客户端API
- `GET /client/api/operators` - 获取所有操作员信息
- `GET /client/api/operators/filter` - 根据条件过滤操作员
- `POST /client/api/order` - 创建订单

### 管理端API
- `GET /admin/api/operators` - 获取所有操作员
- `GET /admin/api/operator/{id}` - 获取特定操作员详情
- `POST /admin/api/operator` - 创建新操作员
- `PUT /admin/api/operator/{id}` - 更新操作员信息
- `DELETE /admin/api/operator/{id}` - 删除操作员
- `GET /admin/api/dashboard/stats` - 获取仪表板统计信息
- `GET /admin/api/dashboard/charts` - 获取仪表板图表数据

## 特色功能
- **双端分离架构**: 客户端和管理端完全独立
- **智能调度系统**: 基于96位时间槽的精确时间管理
- **实时数据分析**: 收入趋势可视化（每日/每小时）
- **多维度筛选**: 价格、军衔、可用性等多条件筛选
- **中英双语界面**: 支持中文界面显示

## 开发说明
项目采用模块化设计，各组件职责明确：
- `database/models.py`: 数据库模型定义
- `database/queries.py`: 数据库查询原子操作
- `client/services.py`: 客户端业务逻辑
- `admin/services.py`: 管理端业务逻辑
- `main/app.py`: 应用程序主入口