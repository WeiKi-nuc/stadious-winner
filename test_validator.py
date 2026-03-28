#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据校验模块单元测试
测试 LogValidator 类的各项功能
"""

import pytest
from mod_validator import LogValidator


class TestLogValidator:
    """测试日志校验器"""

    def setup_method(self):
        """初始化测试"""
        self.validator = LogValidator()

    # 时间戳校验测试
    @pytest.mark.parametrize("timestamp, expected_valid", [
        ("2024-01-01T12:00:00", True),
        ("2024-01-01T12:00:00.123", True),
        ("2024-01-01T12:00:00Z", True),
        ("2024-01-01T12:00:00+08:00", True),
    ])
    def test_iso8601_valid_formats(self, timestamp, expected_valid):
        """测试有效的ISO8601格式时间戳"""
        bool_valid, str_normalized, str_error = self.validator.validate_timestamp(timestamp)
        assert bool_valid == expected_valid
        if expected_valid:
            assert str_normalized is not None
            assert str_error is None

    @pytest.mark.parametrize("timestamp, expected_valid", [
        ("2024-01-01 12:00:00", True),
        ("2024/01/01 12:00:00", True),
        ("01/01/2024 12:00:00", True),
    ])
    def test_common_formats(self, timestamp, expected_valid):
        """测试常见格式时间戳"""
        bool_valid, str_normalized, str_error = self.validator.validate_timestamp(timestamp)
        assert bool_valid == expected_valid
        if expected_valid:
            assert str_normalized is not None
            assert str_error is None

    @pytest.mark.parametrize("timestamp", [
        "",
        None,
        "   ",
        "2024/13/01 12:00:00",
        "2024-01-01 25:00:00",
        "invalid_format",
    ])
    def test_invalid_timestamp(self, timestamp):
        """测试无效的时间戳格式"""
        bool_valid, str_normalized, str_error = self.validator.validate_timestamp(timestamp)
        assert bool_valid is False
        assert str_normalized is None
        assert str_error is not None

    # 日志级别校验测试
    @pytest.mark.parametrize("level", [
        "DEBUG",
        "INFO",
        "WARN",
        "ERROR",
        "FATAL",
    ])
    def test_valid_levels(self, level):
        """测试所有有效日志级别"""
        bool_valid, str_normalized, str_error = self.validator.validate_level(level)
        assert bool_valid is True
        assert str_normalized == level
        assert str_error is None

    @pytest.mark.parametrize("input_level, expected", [
        ("debug", "DEBUG"),
        ("Debug", "DEBUG"),
        ("DEBUG   ", "DEBUG"),
        ("info", "INFO"),
        ("  Info  ", "INFO"),
        ("warn", "WARN"),
        ("error", "ERROR"),
        ("fatal", "FATAL"),
    ])
    def test_level_case_insensitive(self, input_level, expected):
        """测试大小写混合和前后空格的情况"""
        bool_valid, str_normalized, str_error = self.validator.validate_level(input_level)
        assert bool_valid is True
        assert str_normalized == expected
        assert str_error is None

    @pytest.mark.parametrize("level", [
        "",
        None,
        "   ",
        "INVALID",
        "WARNING",
        "ERR",
        "TEST",
    ])
    def test_invalid_level(self, level):
        """测试无效的日志级别"""
        bool_valid, str_normalized, str_error = self.validator.validate_level(level)
        assert bool_valid is False
        assert str_normalized is None
        assert str_error is not None

    # 内容校验测试
    def test_normal_content(self):
        """测试正常内容"""
        str_content = "这是一条正常的日志消息 User login successful"
        bool_valid, str_cleaned, str_error = self.validator.validate_content(str_content)
        assert bool_valid is True
        assert str_cleaned == str_content
        assert str_error is None

    def test_content_with_special_chars(self):
        """测试包含特殊字符的内容"""
        str_content = "日志内容~!@#$%^&*()_+{}|:<>?`-=[];',./带有特殊字符"
        bool_valid, str_cleaned, str_error = self.validator.validate_content(str_content)
        assert bool_valid is True
        assert str_cleaned is not None
        assert str_error is None

    @pytest.mark.parametrize("content", [
        "",
        None,
        "   ",
    ])
    def test_empty_content(self, content):
        """测试空内容"""
        bool_valid, str_cleaned, str_error = self.validator.validate_content(content)
        assert bool_valid is False
        assert str_cleaned is None
        assert str_error is not None

    # 完整记录校验测试
    def test_validate_valid_record(self):
        """测试校验有效记录"""
        dict_record = {
            "timestamp": "2024-01-01T12:00:00",
            "level": "INFO",
            "content": "测试日志内容"
        }
        bool_valid, dict_cleaned, lst_errors = self.validator.validate_record(dict_record)
        assert bool_valid is True
        assert dict_cleaned is not None
        assert lst_errors is None

    def test_validate_record_missing_field(self):
        """测试缺少字段的记录"""
        dict_record = {
            "timestamp": "2024-01-01T12:00:00",
            "content": "测试日志内容"
        }
        bool_valid, dict_cleaned, lst_errors = self.validator.validate_record(dict_record)
        assert bool_valid is False
        assert lst_errors is not None
        assert len(lst_errors) > 0

    def test_validate_record_multiple_errors(self):
        """测试有多个错误的记录"""
        dict_record = {
            "timestamp": "invalid",
            "level": "INVALID",
            "content": ""
        }
        bool_valid, dict_cleaned, lst_errors = self.validator.validate_record(dict_record)
        assert bool_valid is False
        assert lst_errors is not None
        assert len(lst_errors) >= 3


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
