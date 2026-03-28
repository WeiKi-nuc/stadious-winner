#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
API 集成测试
测试 FastAPI 接口的各项功能
"""

import os
import json
import pytest
from fastapi.testclient import TestClient

from api import app


client = TestClient(app)


class TestAPIEndpoints:
    """API 端点测试类"""
    
    # ============ 根路径测试 ============
    
    def test_root_endpoint(self):
        """测试根路径"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data
        assert "docs" in data
    
    def test_health_check(self):
        """测试健康检查"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data
        assert "services" in data
    
    # ============ 单条记录校验测试 ============
    
    class TestValidateRecord:
        """单条记录校验测试"""
        
        def test_validate_valid_record(self):
            """测试校验有效记录"""
            payload = {
                "timestamp": "2024-03-18T08:15:30",
                "level": "INFO",
                "content": "系统启动成功"
            }
            response = client.post("/api/validate/record", json=payload)
            assert response.status_code == 200
            data = response.json()
            assert data["valid"] is True
            assert data["cleaned_data"] is not None
            assert data["errors"] is None
        
        def test_validate_invalid_timestamp(self):
            """测试校验无效时间戳"""
            payload = {
                "timestamp": "invalid",
                "level": "INFO",
                "content": "测试内容"
            }
            response = client.post("/api/validate/record", json=payload)
            assert response.status_code == 200
            data = response.json()
            assert data["valid"] is False
            assert data["errors"] is not None
        
        def test_validate_invalid_level(self):
            """测试校验无效级别"""
            payload = {
                "timestamp": "2024-03-18T08:15:30",
                "level": "INVALID",
                "content": "测试内容"
            }
            response = client.post("/api/validate/record", json=payload)
            assert response.status_code == 200
            data = response.json()
            assert data["valid"] is False
        
        def test_validate_empty_content(self):
            """测试校验空内容"""
            payload = {
                "timestamp": "2024-03-18T08:15:30",
                "level": "INFO",
                "content": ""
            }
            response = client.post("/api/validate/record", json=payload)
            assert response.status_code == 200
            data = response.json()
            assert data["valid"] is False
        
        def test_validate_case_insensitive_level(self):
            """测试级别大小写不敏感"""
            payload = {
                "timestamp": "2024-03-18T08:15:30",
                "level": "info",
                "content": "测试内容"
            }
            response = client.post("/api/validate/record", json=payload)
            assert response.status_code == 200
            data = response.json()
            assert data["valid"] is True
            assert data["cleaned_data"]["level"] == "INFO"
    
    # ============ 文件校验测试 ============
    
    class TestValidateFile:
        """文件校验测试"""
        
        def test_validate_valid_csv_file(self):
            """测试校验有效 CSV 文件"""
            csv_content = """timestamp,level,content
2024-03-18T08:00:00,INFO,记录1
2024-03-18T09:00:00,DEBUG,记录2
"""
            response = client.post(
                "/api/validate/file",
                files={"file": ("test.csv", csv_content, "text/csv")}
            )
            assert response.status_code == 200
            data = response.json()
            assert data["valid_count"] == 2
            assert data["invalid_count"] == 0
            assert data["total_count"] == 2
        
        def test_validate_invalid_csv_file(self):
            """测试校验包含无效数据的 CSV 文件"""
            csv_content = """timestamp,level,content
2024-03-18T08:00:00,INFO,有效记录
invalid,INFO,无效时间戳
2024-03-18T09:00:00,INVALID,无效级别
"""
            response = client.post(
                "/api/validate/file",
                files={"file": ("test.csv", csv_content, "text/csv")}
            )
            assert response.status_code == 200
            data = response.json()
            assert data["valid_count"] == 1
            assert data["invalid_count"] == 2
            assert len(data["errors"]) == 2
        
        def test_validate_valid_json_file(self):
            """测试校验有效 JSON 文件"""
            json_data = {
                "data": [
                    {"timestamp": "2024-03-18T08:00:00", "level": "INFO", "content": "记录1"},
                    {"timestamp": "2024-03-18T09:00:00", "level": "DEBUG", "content": "记录2"}
                ]
            }
            response = client.post(
                "/api/validate/file",
                files={"file": ("test.json", json.dumps(json_data), "application/json")}
            )
            assert response.status_code == 200
            data = response.json()
            assert data["valid_count"] == 2
            assert data["invalid_count"] == 0
        
        def test_validate_unsupported_file(self):
            """测试校验不支持的文件格式"""
            response = client.post(
                "/api/validate/file",
                files={"file": ("test.txt", "some content", "text/plain")}
            )
            assert response.status_code == 400
    
    # ============ 分析测试 ============
    
    class TestAnalyze:
        """分析功能测试"""
        
        def test_analyze_logs(self):
            """测试日志分析"""
            payload = {
                "records": [
                    {"timestamp": "2024-03-18T08:00:00", "level": "INFO", "content": "系统启动成功"},
                    {"timestamp": "2024-03-18T09:00:00", "level": "DEBUG", "content": "调试信息"},
                    {"timestamp": "2024-03-18T10:00:00", "level": "INFO", "content": "用户登录成功"},
                ]
            }
            response = client.post("/api/analyze", json=payload)
            assert response.status_code == 200
            data = response.json()
            assert data["total_records"] == 3
            assert "level_stats" in data
            assert "hourly_stats" in data
            assert "top_keywords" in data
            assert data["level_stats"]["INFO"] == 2
            assert data["level_stats"]["DEBUG"] == 1
        
        def test_analyze_empty_records(self):
            """测试空记录分析"""
            payload = {"records": []}
            response = client.post("/api/analyze", json=payload)
            assert response.status_code == 200
            data = response.json()
            assert data["total_records"] == 0
            assert data["level_stats"] == {}
            assert data["top_keywords"] == []
    
    # ============ 处理流程测试 ============
    
    class TestProcess:
        """处理流程测试"""
        
        def test_process_endpoint(self):
            """测试处理端点"""
            response = client.post("/api/process")
            assert response.status_code == 200
            data = response.json()
            assert "success" in data
            assert "message" in data
    
    # ============ 报告和统计测试 ============
    
    class TestReportAndStats:
        """报告和统计测试"""
        
        def test_get_report_not_found(self):
            """测试获取不存在的报告"""
            # 先执行处理流程
            client.post("/api/process")
            
            response = client.get("/api/report")
            # 如果报告存在则返回 200，否则可能返回 404
            assert response.status_code in [200, 404]
        
        def test_get_stats_not_found(self):
            """测试获取不存在的统计"""
            # 先执行处理流程
            client.post("/api/process")
            
            response = client.get("/api/stats")
            # 如果统计文件存在则返回 200，否则可能返回 404
            assert response.status_code in [200, 404]


class TestAPIWorkflow:
    """完整工作流测试"""
    
    def test_complete_workflow(self):
        """测试完整工作流程"""
        # 1. 校验单条记录
        record = {
            "timestamp": "2024-03-18T08:15:30",
            "level": "INFO",
            "content": "系统启动成功"
        }
        response = client.post("/api/validate/record", json=record)
        assert response.status_code == 200
        assert response.json()["valid"] is True
        
        # 2. 分析日志
        analyze_payload = {
            "records": [
                {"timestamp": "2024-03-18T08:00:00", "level": "INFO", "content": "记录1"},
                {"timestamp": "2024-03-18T09:00:00", "level": "ERROR", "content": "记录2"},
            ]
        }
        response = client.post("/api/analyze", json=analyze_payload)
        assert response.status_code == 200
        data = response.json()
        assert data["total_records"] == 2
        
        # 3. 执行处理流程
        response = client.post("/api/process")
        assert response.status_code == 200


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
