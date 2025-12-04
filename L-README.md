# 项目名称

项目简介。

## 目录结构

```
├── app/              # 主应用目录
│   ├── migrations/   # 数据库迁移文件
│   └── __init__.py   # 应用初始化文件
├── tests/            # 测试目录
├── static/           # 静态文件目录
├── templates/        # 模板文件目录
├── docs/             # 文档目录
├── requirements/     # 依赖文件目录
├── tools/            # 工具脚本目录
├── .env/             # 环境变量目录
└── README.md         # 项目说明文件
```

## 安装与运行

1. 克隆项目：
   ```bash
   git clone <项目地址>
   cd <项目名称>
   ```

2. 创建虚拟环境并安装依赖：
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   venv\Scripts\activate  # Windows
   pip install -r requirements/base.txt
   ```

3. 配置环境变量：
   ```bash
   cp .env.example .env
   # 编辑 .env 文件配置环境变量
   ```

4. 运行应用：
   ```bash
   python -m app
   ```

## 开发指南

### 安装开发依赖

```bash
pip install -r requirements/dev.txt
```

### 运行测试

```bash
python -m pytest tests/
```

## 文档

详细文档请查看 `docs/` 目录。