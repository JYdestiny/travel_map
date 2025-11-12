# 环境变量配置说明

本文档说明旅行地图应用支持的所有环境变量配置。

## 当前使用的环境变量

### 1. Flask 应用配置

#### `FLASK_ENV`
- **说明**: Flask 运行环境
- **类型**: 字符串
- **可选值**: 
  - `production` - 生产环境（关闭调试模式）
  - `development` - 开发环境（开启调试模式）
  - 其他值 - 默认作为开发环境
- **默认值**: `production` (Dockerfile中设置)
- **使用位置**: 
  - `app.py` 第397行: `debug_mode = os.getenv('FLASK_ENV') != 'production'`
  - `Dockerfile` 第11行
  - `docker-compose.yml` 第10行
- **示例**:
  ```bash
  export FLASK_ENV=production
  # 或
  export FLASK_ENV=development
  ```

#### `FLASK_HOST`
- **说明**: Flask 应用绑定的主机地址
- **类型**: 字符串 (IP地址)
- **默认值**: `0.0.0.0` (允许所有网络接口访问)
- **使用位置**: 
  - `app.py` 第398行: `host = os.getenv('FLASK_HOST', '0.0.0.0')`
  - `docker-compose.yml` 第11行
- **可选值**:
  - `0.0.0.0` - 监听所有网络接口（推荐用于容器）
  - `127.0.0.1` - 仅本地访问
  - `localhost` - 仅本地访问
- **示例**:
  ```bash
  export FLASK_HOST=0.0.0.0
  ```

#### `FLASK_PORT`
- **说明**: Flask 应用监听的端口号
- **类型**: 整数
- **默认值**: `5000`
- **使用位置**: 
  - `app.py` 第399行: `port = int(os.getenv('FLASK_PORT', 5000))`
  - `docker-compose.yml` 第12行
- **注意**: 在 macOS 上，5000 端口可能被 AirPlay 占用，建议使用 8080
- **示例**:
  ```bash
  export FLASK_PORT=8080
  ```

#### `FLASK_APP`
- **说明**: Flask 应用入口文件
- **类型**: 字符串
- **默认值**: `app.py`
- **使用位置**: `Dockerfile` 第10行
- **说明**: Flask CLI 工具使用此变量定位应用
- **示例**:
  ```bash
  export FLASK_APP=app.py
  ```

### 2. Python 运行时配置

#### `PYTHONDONTWRITEBYTECODE`
- **说明**: 禁用 Python 字节码文件 (.pyc) 生成
- **类型**: 字符串 (`1` 或 `0`)
- **默认值**: `1` (Dockerfile中设置)
- **使用位置**: `Dockerfile` 第8行
- **作用**: 减少容器镜像大小，避免缓存文件
- **示例**:
  ```bash
  export PYTHONDONTWRITEBYTECODE=1
  ```

#### `PYTHONUNBUFFERED`
- **说明**: 禁用 Python 输出缓冲
- **类型**: 字符串 (`1` 或 `0`)
- **默认值**: `1` (Dockerfile中设置)
- **使用位置**: `Dockerfile` 第9行
- **作用**: 确保日志实时输出，便于调试
- **示例**:
  ```bash
  export PYTHONUNBUFFERED=1
  ```

## 硬编码配置（建议改为环境变量）

以下配置当前在代码中硬编码，建议改为环境变量以支持灵活配置：

### `SECRET_KEY`
- **当前位置**: `app.py` 第11行
- **当前值**: `'your-secret-key-change-in-production'`
- **建议**: 使用环境变量 `SECRET_KEY`
- **安全提示**: 生产环境必须使用强随机密钥

### `SQLALCHEMY_DATABASE_URI`
- **当前位置**: `app.py` 第12行
- **当前值**: `'sqlite:///travel_map.db'`
- **建议**: 使用环境变量 `DATABASE_URL`
- **示例**: 
  - SQLite: `sqlite:///travel_map.db`
  - PostgreSQL: `postgresql://user:password@localhost/travel_map`
  - MySQL: `mysql://user:password@localhost/travel_map`

### `UPLOAD_FOLDER`
- **当前位置**: `app.py` 第14行
- **当前值**: `'uploads'`
- **建议**: 使用环境变量 `UPLOAD_FOLDER`

### `MAX_CONTENT_LENGTH`
- **当前位置**: `app.py` 第15行
- **当前值**: `16 * 1024 * 1024` (16MB)
- **建议**: 使用环境变量 `MAX_UPLOAD_SIZE`

## 环境变量使用示例

### 本地开发环境

```bash
# 设置开发环境
export FLASK_ENV=development
export FLASK_HOST=127.0.0.1
export FLASK_PORT=5000
export FLASK_APP=app.py

# 运行应用
python app.py
```

### Docker 容器运行

```bash
# 使用环境变量运行容器
docker run -d \
  -p 8080:5000 \
  -e FLASK_ENV=production \
  -e FLASK_HOST=0.0.0.0 \
  -e FLASK_PORT=5000 \
  --name travel-map \
  travel-map:latest
```

### Docker Compose

在 `docker-compose.yml` 中配置：

```yaml
services:
  travel-map:
    environment:
      - FLASK_ENV=production
      - FLASK_HOST=0.0.0.0
      - FLASK_PORT=5000
```

### 使用 .env 文件（推荐）

创建 `.env` 文件：

```bash
# .env
FLASK_ENV=production
FLASK_HOST=0.0.0.0
FLASK_PORT=5000
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///travel_map.db
UPLOAD_FOLDER=uploads
MAX_UPLOAD_SIZE=16777216
```

然后在代码中加载（需要安装 `python-dotenv`）：

```python
from dotenv import load_dotenv
load_dotenv()
```

## 环境变量优先级

1. **系统环境变量** (最高优先级)
2. **.env 文件**
3. **docker-compose.yml 中的 environment**
4. **Dockerfile 中的 ENV**
5. **代码中的默认值** (最低优先级)

## 检查当前环境变量

```bash
# 查看所有 Flask 相关环境变量
env | grep FLASK

# 查看 Python 相关环境变量
env | grep PYTHON

# 在容器中查看
docker exec travel-map env | grep FLASK
```

## 生产环境建议

1. **使用强随机 SECRET_KEY**
   ```bash
   # 生成随机密钥
   python -c "import secrets; print(secrets.token_hex(32))"
   ```

2. **使用环境变量管理敏感信息**
   - 不要将密钥提交到代码仓库
   - 使用密钥管理服务（如 AWS Secrets Manager, HashiCorp Vault）

3. **配置数据库连接**
   - 生产环境建议使用 PostgreSQL 或 MySQL
   - 通过环境变量配置数据库连接字符串

4. **设置合适的文件上传限制**
   - 根据实际需求调整 `MAX_CONTENT_LENGTH`

## 完整环境变量列表

| 变量名 | 类型 | 默认值 | 必需 | 说明 |
|--------|------|--------|------|------|
| `FLASK_ENV` | string | `production` | 否 | Flask 运行环境 |
| `FLASK_HOST` | string | `0.0.0.0` | 否 | 绑定主机地址 |
| `FLASK_PORT` | int | `5000` | 否 | 监听端口 |
| `FLASK_APP` | string | `app.py` | 否 | 应用入口文件 |
| `PYTHONDONTWRITEBYTECODE` | string | `1` | 否 | 禁用字节码 |
| `PYTHONUNBUFFERED` | string | `1` | 否 | 禁用输出缓冲 |

## 未来改进建议

1. 将 `SECRET_KEY` 改为环境变量
2. 将 `DATABASE_URL` 改为环境变量
3. 将 `UPLOAD_FOLDER` 改为环境变量
4. 添加 `.env.example` 文件作为配置模板
5. 支持从 `.env` 文件加载配置

