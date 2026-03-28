#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FastAPI 接口测试
使用 httpx 测试 API 端点
"""

import pytest
import os
import sys
import json
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient

try:
    from api import app
except ImportError:
    pytest.skip("API 模块导入失败", allow_module_level=True)


@pytest.fixture
def client():
    """创建测试客户端"""
    return TestClient(app)


class TestValidateRecordAPI:
    """单条记录校验 API 测试"""
    
    def test_validate_valid_record(self, client):
        """测试校验有效记录"""
        response = client.post(
            "/api/validate/record",
            json={
                "timestamp": "2024-01-15T10:00:00",
                "level": "INFO",
                "content": "系统启动成功"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["is_valid"] is True
        assert data["cleaned_data"]["level"] == "INFO"
    
    def test_validate_invalid_timestamp(self, client):
        """测试校验无效时间戳"""
        response = client.post(
            "/api/validate/record",
            json={
                "timestamp": "invalid",
                "level": "INFO",
                "content": "测试内容"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["is_valid"] is False
        assert data["errors"] is not None
    
    def test_validate_invalid_level(self, client):
        """测试校验无效级别"""
        response = client.post(
            "/api/validate/record",
            json={
                "timestamp": "2024-01-15T10:00:00",
                "level": "INVALID",
                "content": "测试内容"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["is_valid"] is False
    
    def test_validate_empty_content(self, client):
        """测试校验空内容"""
        response = client.post(
            "/api/validate/record",
            json={
                "timestamp": "2024-01-15T10:00:00",
                "level": "INFO",
                "content": ""
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["is_valid"] is False


class TestValidateFileAPI:
    """文件校验 API 测试"""
    
    def test_validate_csv_file(self, client):
        """测试校验 CSV 文件"""
        csv_content = "timestamp,level,content\n2024-01-15T10:00:00,INFO,系统启动\n2024-01-15T10:30:00,ERROR,连接失败\n".encode('utf-8')
        response = client.post(
            "/api/validate/file",
            files={"file": ("test.csv", csv_content, "text/csv")}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["valid_count"] == 2
        assert data["invalid_count"] == 0
    
    def test_validate_json_file(self, client):
        """测试校验 JSON 文件"""
        json_content = json.dumps([
            {"timestamp": "2024-01-15T10:00:00", "level": "INFO", "content": "测试"}
        ]).encode('utf-8')
        
        response = client.post(
            "/api/validate/file",
            files={"file": ("test.json", json_content, "application/json")}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["valid_count"] == 1
    
    def test_validate_unsupported_format(self, client):
        """测试不支持的文件格式"""
        response = client.post(
            "/api/validate/file",
            files={"file": ("test.txt", b"some content", "text/plain")}
        )
        
        assert response.status_code == 400


class TestAnalyzeAPI:
    """分析 API 测试"""
    
    def test_analyze_data(self, client):
        """测试分析数据"""
        response = client.post(
            "/api/analyze",
            json={
                "records": [
                    {"timestamp": "2024-01-15T08:00:00", "level": "INFO", "content": "系统启动"},
                    {"timestamp": "2024-01-15T09:00:00", "level": "ERROR", "content": "连接失败"},
                    {"timestamp": "2024-01-15T10:00:00", "level": "INFO", "content": "恢复成功"}
                ]
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["total_records"] == 3
        assert "level_stats" in data
        assert "hourly_stats" in data
        assert "top_keywords" in data
    
    def test_analyze_empty_data(self, client):
        """测试分析空数据"""
        response = client.post(
            "/api/analyze",
            json={"records": []}
        )
        
        assert response.status_code == 400


class TestHealthAPI:
    """健康检查 API 测试"""
    
    def test_health_check(self, client):
        """测试健康检查"""
        response = client.get("/api/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"


class TestReportAndStatsAPI:
    """报告和统计 API 测试"""
    
    def test_get_report_success(self, client):
        """测试获取报告成功"""
        response = client.get("/api/report")
        assert response.status_code in [200, 404]
    
    def test_get_stats_success(self, client):
        """测试获取统计数据成功"""
        response = client.get("/api/stats")
        assert response.status_code in [200, 404]


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
