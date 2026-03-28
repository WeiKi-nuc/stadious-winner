# 日志数据处理项目测试方案

## 项目概述

本项目为日志数据处理工具提供完整的测试方案，包括 FastAPI 测试接口服务、单元测试和集成测试。

## 测试文件结构

```
.
├── api.py                      # FastAPI 测试接口服务
├── test_validator.py           # 数据校验模块单元测试
├── test_analyzer.py            # 数据分析模块单元测试
├── test_processor.py           # 数据处理模块单元测试
├── test_api_integration.py     # API 集成测试
├── tests/
│   └── data/
│       ├── test_valid_logs.csv     # 有效测试数据(CSV)
│       ├── test_invalid_logs.csv   # 无效测试数据(CSV)
│       ├── test_valid_logs.json    # 有效测试数据(JSON)
│       └── test_invalid_logs.json  # 无效测试数据(JSON)
└── TEST_README.md              # 测试说明文档
```

## 环境要求

- Python 3.8+
- pytest
- pytest-cov
- fastapi
- uvicorn
- httpx

## 安装依赖

```bash
pip install pytest pytest-cov fastapi uvicorn httpx
```

## 测试执行说明

### 1. 启动 FastAPI 测试服务

```bash
# 方式1：直接运行
python api.py

# 方式2：使用 uvicorn
uvicorn api:app --reload --host 0.0.0.0 --port 8000
```

服务启动后，可以访问：
- API 文档：http://localhost:8000/docs
- 健康检查：http://localhost:8000/health

### 2. 运行单元测试

```bash
# 运行所有单元测试
python -m pytest test_validator.py test_analyzer.py test_processor.py -v

# 运行单个测试文件
python -m pytest test_validator.py -v
python -m pytest test_analyzer.py -v
python -m pytest test_processor.py -v
```

### 3. 运行 API 集成测试

```bash
python -m pytest test_api_integration.py -v
```

### 4. 运行所有测试

```bash
python -m pytest -v
```

### 5. 生成测试覆盖率报告

```bash
# 生成终端和 HTML 覆盖率报告
python -m pytest test_validator.py test_analyzer.py test_processor.py \
    --cov=mod_validator --cov=mod_analyzer --cov=mod_processor \
    --cov-report=term-missing --cov-report=html

# 查看 HTML 报告
# 打开 htmlcov/index.html
```

## API 接口说明

### 1. 校验单条日志记录

**POST** `/api/validate/record`

请求体：
```json
{
    "timestamp": "2024-03-18T08:15:30",
    "level": "INFO",
    "content": "系统启动成功"
}
```

响应：
```json
{
    "valid": true,
    "cleaned_data": {
        "timestamp": "2024-03-18T08:15:30",
        "level": "INFO",
        "content": "系统启动成功"
    },
    "errors": null
}
```

### 2. 校验上传的日志文件

**POST** `/api/validate/file`

请求：multipart/form-data，上传 CSV 或 JSON 文件

响应：
```json
{
    "valid_count": 10,
    "invalid_count": 2,
    "total_count": 12,
    "errors": [
        {
            "line": 3,
            "original": {...},
            "errors": ["无法解析时间戳格式: invalid"]
        }
    ]
}
```

### 3. 分析日志数据

**POST** `/api/analyze`

请求体：
```json
{
    "records": [
        {"timestamp": "2024-03-18T08:00:00", "level": "INFO", "content": "记录1"},
        {"timestamp": "2024-03-18T09:00:00", "level": "ERROR", "content": "记录2"}
    ]
}
```

响应：
```json
{
    "total_records": 2,
    "level_stats": {"INFO": 1, "ERROR": 1},
    "hourly_stats": {"08:00-09:00": 1, "09:00-10:00": 1},
    "top_keywords": [{"keyword": "记录", "count": 2}]
}
```

### 4. 执行完整处理流程

**POST** `/api/process`

响应：
```json
{
    "success": true,
    "report_path": "build/dist/analysis_report.md",
    "stats_path": "build/dist/summary_stats.json",
    "message": "数据处理完成，报告已生成"
}
```

### 5. 获取分析报告

**GET** `/api/report`

返回 Markdown 格式的分析报告。

### 6. 获取统计数据

**GET** `/api/stats`

返回 JSON 格式的统计结果。

## 测试覆盖情况

| 模块 | 覆盖率 | 说明 |
|------|--------|------|
| mod_validator.py | 91% | 时间戳、级别、内容校验 |
| mod_analyzer.py | 100% | 级别统计、小时统计、关键词提取 |
| mod_processor.py | 96% | 报告生成、数据处理流程 |
| **总体** | **95%** | 超过 80% 目标 |

## 测试用例说明

### 时间戳校验测试
- 有效的 ISO8601 格式（带时区、毫秒等）
- 常见格式（空格分隔、斜杠分隔等）
- 无效格式（空值、错误格式、无效日期）

### 日志级别校验测试
- 所有有效级别（DEBUG/INFO/WARN/ERROR/FATAL）
- 大小写不敏感
- 无效级别

### 内容校验测试
- 正常内容
- 包含特殊字符的内容
- 空内容

### 分析功能测试
- 级别统计
- 小时统计
- 关键词提取（中英文）
- 停用词过滤

## 注意事项

1. 运行测试前确保项目依赖已安装
2. 测试会创建临时文件，测试结束后自动清理
3. 集成测试会实际调用处理流程，确保输入目录有测试数据
4. API 测试使用 FastAPI 的 TestClient，无需启动实际服务
