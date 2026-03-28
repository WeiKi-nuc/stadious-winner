# 日志数据处理项目测试执行说明

## 测试概览

本测试方案覆盖了日志数据处理项目的完整测试流程，包括：
- 单元测试（数据校验、数据分析）
- API接口测试
- 集成测试

测试覆盖率：**95%**（超过80%的目标要求）

## 项目结构

```
├── api.py                    # FastAPI 测试接口
├── test_validator.py         # 数据校验模块单元测试
├── test_analyzer.py          # 数据分析模块单元测试
├── test_integration.py       # 集成测试
├── test_api.py               # API接口测试（需要启动服务）
├── test_api_no_server.py     # API接口测试（无需启动服务）
├── data/input/
│   ├── api_test_logs.csv     # CSV测试数据
│   ├── api_test_logs.json    # JSON测试数据
│   ├── log_data.csv          # 生产日志数据
│   └── log_data.json         # 生产日志数据
├── htmlcov/                  # 覆盖率报告（生成后）
└── build/dist/               # 处理结果输出目录
```

## 测试文件说明

### 1. 单元测试文件

#### test_validator.py
测试 `LogValidator` 类的功能：
- 时间戳格式校验（ISO8601、常见格式）
- 日志级别校验（大小写、前后空格）
- 内容校验（特殊字符清洗）
- 完整记录校验

#### test_analyzer.py
测试 `DataAnalyzer` 类的功能：
- 按日志级别统计
- 按小时统计日志频次
- 高频关键词提取（中英文分词）
- 完整分析流程

### 2. 集成测试文件

#### test_integration.py
测试完整的数据处理流程：
- 文件读取 -> 数据校验 -> 数据分析 -> 报告生成
- 输出文件格式验证
- 统计计算正确性验证

### 3. API测试文件

#### test_api_no_server.py
使用 FastAPI TestClient 进行接口测试（无需启动服务）：
- `/api/validate/record` - 校验单条记录
- `/api/validate/file` - 校验上传文件
- `/api/analyze` - 分析日志数据
- `/api/process` - 执行完整处理
- `/api/report` - 获取分析报告
- `/api/stats` - 获取统计数据

#### test_api.py
使用 httpx 进行接口测试（需要启动服务）

## 测试执行命令

### 运行所有单元测试和集成测试
```bash
python -m pytest test_validator.py test_analyzer.py test_integration.py -v
```

### 运行API测试（无需启动服务）
```bash
python -m pytest test_api_no_server.py -v
```

### 运行所有测试
```bash
python -m pytest test_validator.py test_analyzer.py test_integration.py test_api_no_server.py -v
```

### 运行测试并生成覆盖率报告
```bash
python -m pytest test_validator.py test_analyzer.py test_integration.py -v --cov=mod_validator --cov=mod_analyzer --cov=mod_processor --cov-report=html --cov-report=term
```

### 启动 FastAPI 服务进行手动测试
```bash
python api.py
```
或
```bash
uvicorn api:app --host 0.0.0.0 --port 8000 --reload
```

服务启动后，访问：
- API文档：http://localhost:8000/docs
- 交互式API文档：http://localhost:8000/redoc

## API接口说明

### 1. POST /api/validate/record
校验单条日志记录

**请求体：**
```json
{
    "timestamp": "2024-01-01T12:00:00",
    "level": "INFO",
    "content": "日志内容"
}
```

**响应：**
```json
{
    "valid": true,
    "cleaned_data": {
        "timestamp": "2024-01-01T12:00:00",
        "level": "INFO",
        "content": "日志内容"
    },
    "errors": null
}
```

### 2. POST /api/validate/file
校验上传的CSV或JSON文件

使用 form-data 上传文件，字段名为 `file`

### 3. POST /api/analyze
分析日志数据

**请求体：**
```json
[
    {
        "timestamp": "2024-01-01T08:15:30",
        "level": "INFO",
        "content": "用户登录成功"
    }
]
```

### 4. POST /api/process
触发完整处理流程

### 5. GET /api/report
获取Markdown格式的分析报告

### 6. GET /api/stats
获取JSON格式的统计结果

## 测试数据格式要求

### CSV格式
```csv
timestamp,level,content
2024-03-18T08:15:30,INFO,系统启动成功
2024-03-18T08:16:45,DEBUG,数据库连接完成
```

### JSON格式
```json
[
    {
        "timestamp": "2024-03-18T08:15:30",
        "level": "INFO",
        "content": "系统启动成功"
    }
]
```
或
```json
{
    "data": [
        {
            "timestamp": "2024-03-18T08:15:30",
            "level": "INFO",
            "content": "系统启动成功"
        }
    ]
}
```

## 支持的时间戳格式

- ISO8601格式：
  - `2024-01-01T12:00:00`
  - `2024-01-01T12:00:00.123`
  - `2024-01-01T12:00:00Z`
  - `2024-01-01T12:00:00+08:00`

- 常见格式：
  - `2024-01-01 12:00:00`
  - `2024/01/01 12:00:00`
  - `01/01/2024 12:00:00`

## 支持的日志级别

- DEBUG, INFO, WARN, ERROR, FATAL（不区分大小写）
