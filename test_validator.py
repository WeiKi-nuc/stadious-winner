#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据校验模块单元测试
测试 LogValidator 类的各项功能
"""

import pytest
from mod_validator import LogValidator


class TestLogValidator:
    """LogValidator 测试类"""
    
    @pytest.fixture
    def validator(self):
        """创建校验器实例"""
        return LogValidator()
    
    # ============ 时间戳校验测试 ============
    
    class TestTimestampValidation:
        """时间戳校验测试"""
        
        def test_valid_iso8601_format(self, validator):
            """测试有效的 ISO8601 格式"""
            test_cases = [
                ("2024-03-18T08:15:30", True),
                ("2024-03-18T08:15:30.123", True),
                ("2024-03-18T08:15:30Z", True),
                ("2024-03-18T08:15:30+08:00", True),
                ("2024-03-18T08:15:30-05:00", True),
            ]
            
            for timestamp, expected_valid in test_cases:
                is_valid, normalized, error = validator.validate_timestamp(timestamp)
                assert is_valid == expected_valid, f"时间戳 {timestamp} 校验失败"
                if is_valid:
                    assert normalized is not None
                    assert error is None
        
        def test_valid_common_formats(self, validator):
            """测试常见时间戳格式"""
            test_cases = [
                ("2024-03-18 08:15:30", True),      # 空格分隔
                ("2024/03/18 08:15:30", True),      # 斜杠分隔
                ("18/03/2024 08:15:30", True),      # 日/月/年格式
            ]
            
            for timestamp, expected_valid in test_cases:
                is_valid, normalized, error = validator.validate_timestamp(timestamp)
                assert is_valid == expected_valid, f"时间戳 {timestamp} 校验失败: {error}"
        
        def test_invalid_timestamp_formats(self, validator):
            """测试无效的时间戳格式"""
            test_cases = [
                "",                                 # 空字符串
                "   ",                              # 空白字符
                "invalid",                          # 无效字符串
                "2024-13-01 12:00:00",              # 无效月份
                "2024-03-32 12:00:00",              # 无效日期
                "2024-03-18 25:00:00",              # 无效小时
                "03-18-2024",                       # 错误格式
                "2024/03/18",                       # 缺少时间
            ]
            
            for timestamp in test_cases:
                is_valid, normalized, error = validator.validate_timestamp(timestamp)
                assert is_valid is False, f"时间戳 {timestamp} 应该校验失败"
                assert error is not None
        
        def test_timestamp_none_and_whitespace(self, validator):
            """测试空值和空白字符"""
            # 测试 None (通过 str() 转换)
            is_valid, normalized, error = validator.validate_timestamp(None)
            assert is_valid is False
            
            # 测试纯空白
            is_valid, normalized, error = validator.validate_timestamp("   ")
            assert is_valid is False
            assert "为空" in error
    
    # ============ 日志级别校验测试 ============
    
    class TestLevelValidation:
        """日志级别校验测试"""
        
        def test_all_valid_levels(self, validator):
            """测试所有有效级别"""
            valid_levels = ["DEBUG", "INFO", "WARN", "ERROR", "FATAL"]
            
            for level in valid_levels:
                is_valid, normalized, error = validator.validate_level(level)
                assert is_valid is True, f"级别 {level} 应该有效"
                assert normalized == level
                assert error is None
        
        def test_case_insensitive_levels(self, validator):
            """测试大小写不敏感"""
            test_cases = [
                ("debug", "DEBUG"),
                ("info", "INFO"),
                ("warn", "WARN"),
                ("error", "ERROR"),
                ("fatal", "FATAL"),
                ("Debug", "DEBUG"),
                ("Info", "INFO"),
                ("  INFO  ", "INFO"),  # 带空格
            ]
            
            for input_level, expected_normalized in test_cases:
                is_valid, normalized, error = validator.validate_level(input_level)
                assert is_valid is True, f"级别 {input_level} 应该有效"
                assert normalized == expected_normalized
        
        def test_invalid_levels(self, validator):
            """测试无效级别"""
            invalid_levels = [
                "",
                "   ",
                "INVALID",
                "warning",  # 不是 WARN
                "trace",
                "critical",
                "123",
            ]
            
            for level in invalid_levels:
                is_valid, normalized, error = validator.validate_level(level)
                assert is_valid is False, f"级别 {level} 应该无效"
                assert error is not None
    
    # ============ 内容校验测试 ============
    
    class TestContentValidation:
        """内容校验测试"""
        
        def test_normal_content(self, validator):
            """测试正常内容"""
            test_cases = [
                "系统启动成功",
                "User login successful",
                "数据库连接池初始化完成",
                "Processing request ID 12345",
            ]
            
            for content in test_cases:
                is_valid, cleaned, error = validator.validate_content(content)
                assert is_valid is True
                assert cleaned is not None
                assert error is None
        
        def test_content_with_special_chars(self, validator):
            """测试包含特殊字符的内容"""
            test_cases = [
                ("系统启动成功！", "系统启动成功！"),  # 中文标点保留
                ("Error: connection failed!", "Error connection failed"),
                ("CPU使用率~90%", "CPU使用率90"),
                ("test@example.com", "testexamplecom"),
                ("价格：$100.50", "价格：10050"),  # 中文冒号保留
            ]
            
            for content, expected_cleaned in test_cases:
                is_valid, cleaned, error = validator.validate_content(content)
                assert is_valid is True
                assert cleaned == expected_cleaned
        
        def test_empty_content(self, validator):
            """测试空内容"""
            test_cases = [
                "",
                "   ",
                None,
            ]
            
            for content in test_cases:
                is_valid, cleaned, error = validator.validate_content(content)
                assert is_valid is False
                assert error is not None
                assert "为空" in error
    
    # ============ 完整记录校验测试 ============
    
    class TestRecordValidation:
        """完整记录校验测试"""
        
        def test_valid_record(self, validator):
            """测试有效记录"""
            record = {
                "timestamp": "2024-03-18T08:15:30",
                "level": "INFO",
                "content": "系统启动成功"
            }
            
            is_valid, cleaned, errors = validator.validate_record(record)
            assert is_valid is True
            assert cleaned is not None
            assert errors is None
            assert cleaned["timestamp"] == "2024-03-18T08:15:30"
            assert cleaned["level"] == "INFO"
        
        def test_missing_fields(self, validator):
            """测试缺少字段"""
            # 缺少 timestamp
            record1 = {"level": "INFO", "content": "test"}
            is_valid, cleaned, errors = validator.validate_record(record1)
            assert is_valid is False
            assert any("timestamp" in e for e in errors)
            
            # 缺少 level
            record2 = {"timestamp": "2024-03-18T08:15:30", "content": "test"}
            is_valid, cleaned, errors = validator.validate_record(record2)
            assert is_valid is False
            assert any("level" in e for e in errors)
            
            # 缺少 content
            record3 = {"timestamp": "2024-03-18T08:15:30", "level": "INFO"}
            is_valid, cleaned, errors = validator.validate_record(record3)
            assert is_valid is False
            assert any("content" in e for e in errors)
        
        def test_multiple_errors(self, validator):
            """测试多个错误"""
            record = {
                "timestamp": "invalid",
                "level": "invalid",
                "content": ""
            }
            
            is_valid, cleaned, errors = validator.validate_record(record)
            assert is_valid is False
            assert len(errors) >= 3  # 至少三个错误


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
