#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pytest 配置文件
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@pytest.fixture
def sample_valid_record():
    """有效日志记录样本"""
    return {
        'timestamp': '2024-01-15T10:00:00',
        'level': 'INFO',
        'content': '系统启动成功'
    }


@pytest.fixture
def sample_invalid_record():
    """无效日志记录样本"""
    return {
        'timestamp': 'invalid',
        'level': 'INVALID',
        'content': ''
    }


@pytest.fixture
def sample_records_list():
    """日志记录列表样本"""
    return [
        {'timestamp': '2024-01-15T08:00:00', 'level': 'INFO', 'content': '系统启动成功'},
        {'timestamp': '2024-01-15T08:30:00', 'level': 'DEBUG', 'content': '加载配置文件'},
        {'timestamp': '2024-01-15T09:00:00', 'level': 'WARN', 'content': '内存使用率较高'},
        {'timestamp': '2024-01-15T09:30:00', 'level': 'ERROR', 'content': '数据库连接失败'},
        {'timestamp': '2024-01-15T10:00:00', 'level': 'FATAL', 'content': '系统崩溃'}
    ]
