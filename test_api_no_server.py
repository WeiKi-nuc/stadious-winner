#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
API接口测试（无需启动服务)
使用 TestClient 进行测试
"""

import pytest
from fastapi.testclient import TestClient
from api import app

client = TestClient(app)


class TestAPINoServer:
    """测试API接口"""

    def test_validate_record_valid(self):
        """测试校验有效单条记录"""
        response = client.post(
            "/api/validate/record",
            json={
                "timestamp": "2024-01-01T12:00:00",
                "level": "INFO",
                "content": "测试日志内容"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["valid"] is True
        assert data["cleaned_data"] is not None

    def test_validate_record_invalid_timestamp(self):
        """测试时间戳无效的情况"""
        response = client.post(
            "/api/validate/record",
            json={
                "timestamp": "invalid_timestamp",
                "level": "INFO",
                "content": "测试日志内容"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["valid"] is False
        assert data["errors"] is not None

    def test_validate_record_invalid_level(self):
        """测试日志级别无效的情况"""
        response = client.post(
            "/api/validate/record",
            json={
                "timestamp": "2024-01-01T12:00:00",
                "level": "INVALID",
                "content": "测试日志内容"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["valid"] is False

    def test_validate_file_csv(self):
        """测试校验CSV文件"""
        csv_content = """timestamp,level,content
2024-01-01T08:15:30,INFO,用户登录成功
2024-01-01T08:30:45,DEBUG,数据库连接完成
"""
        files = {"file": ("test_logs.csv", csv_content, "text/csv")}
        response = client.post("/api/validate/file", files=files)
        assert response.status_code == 200
        data = response.json()
        assert data["valid_count"] == 2

    def test_validate_file_json(self):
        """测试校验JSON文件"""
        import json
        json_data = [
            {"timestamp": "2024-01-01T08:15:30", "level": "INFO", "content": "用户登录成功"},
            {"timestamp": "2024-01-01T08:30:45", "level": "DEBUG", "content": "数据库连接完成"},
        ]
        files = {"file": ("test_logs.json", json.dumps(json_data), "application/json")}
        response = client.post("/api/validate/file", files=files)
        assert response.status_code == 200
        data = response.json()
        assert data["valid_count"] == 2

    def test_validate_file_invalid_extension(self):
        """测试上传不支持的文件格式"""
        files = {"file": ("test_logs.txt", "invalid content", "text/plain")}
        response = client.post("/api/validate/file", files=files)
        assert response.status_code == 400

    def test_analyze_logs(self):
        """测试分析日志数据"""
        response = client.post(
            "/api/analyze",
            json=[
                {"timestamp": "2024-01-01T08:15:30", "level": "INFO", "content": "用户登录成功"},
                {"timestamp": "2024-01-01T08:30:45", "level": "DEBUG", "content": "数据库连接完成"},
                {"timestamp": "2024-01-01T09:00:00", "level": "WARN", "content": "内存使用率较高"},
            ]
        )
        assert response.status_code == 200
        data = response.json()
        assert data["total_records"] == 3
        assert "level_stats" in data
        assert "hourly_stats" in data
        assert "top_keywords" in data

    def test_analyze_logs_empty(self):
        """测试分析空数据"""
        response = client.post("/api/analyze", json=[])
        assert response.status_code == 200
        data = response.json()
        assert data["total_records"] == 0

    def test_process_logs(self):
        """测试执行完整处理流程"""
        response = client.post("/api/process")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "report_path" in data
        assert "stats_path" in data

    def test_get_report(self):
        """测试获取分析报告"""
        response = client.get("/api/report")
        assert response.status_code == 200
        data = response.json()
        assert "report" in data

    def test_get_stats(self):
        """测试获取统计数据"""
        response = client.get("/api/stats")
        assert response.status_code == 200
        data = response.json()
        assert "total_records" in data


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

