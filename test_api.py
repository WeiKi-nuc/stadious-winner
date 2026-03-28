#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
API接口测试
使用 httpx 测试 FastAPI 接口
"""

import pytest
import httpx
import json
import os
from pathlib import Path

BASE_URL = "http://localhost:8000"


class TestAPI:
    """测试API接口"""

    @pytest.fixture(scope="class")
    def test_data_dir(self):
        """测试数据目录"""
        return Path(__file__).parent / "data" / "input"

    @pytest.fixture(scope="class")
    def sample_log_record(self):
        """示例日志记录"""
        return {
            "timestamp": "2024-01-01T12:00:00",
            "level": "INFO",
            "content": "测试日志内容"
        }

    @pytest.fixture(scope="class")
    def multiple_log_records(self):
        """多条日志记录"""
        return [
            {"timestamp": "2024-01-01T08:15:30", "level": "INFO", "content": "用户登录成功"},
            {"timestamp": "2024-01-01T08:30:45", "level": "DEBUG", "content": "数据库连接完成"},
            {"timestamp": "2024-01-01T09:00:00", "level": "WARN", "content": "内存使用率较高"},
            {"timestamp": "2024-01-01T10:30:00", "level": "ERROR", "content": "数据库查询超时"},
            {"timestamp": "2024-01-01T11:00:00", "level": "INFO", "content": "系统健康检查通过"},
        ]

    def test_validate_record_valid(self, sample_log_record):
        """测试校验有效单条记录"""
        with httpx.Client() as client:
            response = client.post(
                f"{BASE_URL}/api/validate/record",
                json=sample_log_record
            )
            assert response.status_code == 200
            data = response.json()
            assert data["valid"] is True
            assert data["cleaned_data"] is not None
            assert data["errors"] is None

    def test_validate_record_invalid_timestamp(self, sample_log_record):
        """测试时间戳无效的情况"""
        invalid_record = sample_log_record.copy()
        invalid_record["timestamp"] = "invalid_timestamp"
        
        with httpx.Client() as client:
            response = client.post(
                f"{BASE_URL}/api/validate/record",
                json=invalid_record
            )
            assert response.status_code == 200
            data = response.json()
            assert data["valid"] is False
            assert data["errors"] is not None

    def test_validate_record_invalid_level(self, sample_log_record):
        """测试日志级别无效的情况"""
        invalid_record = sample_log_record.copy()
        invalid_record["level"] = "INVALID"
        
        with httpx.Client() as client:
            response = client.post(
                f"{BASE_URL}/api/validate/record",
                json=invalid_record
            )
            assert response.status_code == 200
            data = response.json()
            assert data["valid"] is False
            assert data["errors"] is not None

    def test_validate_record_empty_content(self, sample_log_record):
        """测试内容为空的情况"""
        invalid_record = sample_log_record.copy()
        invalid_record["content"] = ""
        
        with httpx.Client() as client:
            response = client.post(
                f"{BASE_URL}/api/validate/record",
                json=invalid_record
            )
            assert response.status_code == 200
            data = response.json()
            assert data["valid"] is False
            assert data["errors"] is not None

    def test_validate_file_csv(self):
        """测试校验CSV文件"""
        csv_content = """timestamp,level,content
2024-01-01T08:15:30,INFO,用户登录成功
2024-01-01T08:30:45,DEBUG,数据库连接完成
2024-01-01T09:00:00,WARN,内存使用率较高
"""
        with httpx.Client() as client:
            files = {"file": ("test_logs.csv", csv_content, "text/csv")}
            response = client.post(
                f"{BASE_URL}/api/validate/file",
                files=files
            )
            assert response.status_code == 200
            data = response.json()
            assert "valid_count" in data
            assert "invalid_count" in data
            assert data["valid_count"] == 3
            assert data["invalid_count"] == 0

    def test_validate_file_json(self):
        """测试校验JSON文件"""
        json_data = [
            {"timestamp": "2024-01-01T08:15:30", "level": "INFO", "content": "用户登录成功"},
            {"timestamp": "2024-01-01T08:30:45", "level": "DEBUG", "content": "数据库连接完成"},
        ]
        
        with httpx.Client() as client:
            files = {"file": ("test_logs.json", json.dumps(json_data), "application/json")}
            response = client.post(
                f"{BASE_URL}/api/validate/file",
                files=files
            )
            assert response.status_code == 200
            data = response.json()
            assert "valid_count" in data
            assert "invalid_count" in data
            assert data["valid_count"] == 2
            assert data["invalid_count"] == 0

    def test_validate_file_invalid_extension(self):
        """测试上传不支持的文件格式"""
        with httpx.Client() as client:
            files = {"file": ("test_logs.txt", "invalid content", "text/plain")}
            response = client.post(
                f"{BASE_URL}/api/validate/file",
                files=files
            )
            assert response.status_code == 400

    def test_analyze_logs(self, multiple_log_records):
        """测试分析日志数据"""
        with httpx.Client() as client:
            response = client.post(
                f"{BASE_URL}/api/analyze",
                json=multiple_log_records
            )
            assert response.status_code == 200
            data = response.json()
            assert "total_records" in data
            assert "level_stats" in data
            assert "hourly_stats" in data
            assert "top_keywords" in data
            assert data["total_records"] == 5

    def test_analyze_logs_empty(self):
        """测试分析空数据"""
        with httpx.Client() as client:
            response = client.post(
                f"{BASE_URL}/api/analyze",
                json=[]
            )
            assert response.status_code == 200
            data = response.json()
            assert data["total_records"] == 0

    def test_process_logs(self):
        """测试执行完整处理流程"""
        with httpx.Client() as client:
            response = client.post(f"{BASE_URL}/api/process")
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert "report_path" in data
            assert "stats_path" in data

    def test_get_report(self):
        """测试获取分析报告"""
        with httpx.Client() as client:
            response = client.get(f"{BASE_URL}/api/report")
            assert response.status_code == 200
            data = response.json()
            assert "report" in data
            assert isinstance(data["report"], str)
            assert "# 日志数据分析报告" in data["report"]

    def test_get_stats(self):
        """测试获取统计数据"""
        with httpx.Client() as client:
            response = client.get(f"{BASE_URL}/api/stats")
            assert response.status_code == 200
            data = response.json()
            assert "total_records" in data
            assert "level_stats" in data
            assert "hourly_stats" in data
            assert "top_keywords" in data


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--timeout=30"])
