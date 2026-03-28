#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FastAPI 测试 API 服务
提供日志数据处理系统的测试接口
"""

import os
import tempfile
from typing import Optional, List
from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.responses import JSONResponse, PlainTextResponse
from pydantic import BaseModel

from mod_validator import LogValidator
from mod_analyzer import DataAnalyzer
from mod_processor import DataProcessor, ReportGenerator
from mod_config import PathConfig, OutputConfig
from mod_utils import FileUtils


app = FastAPI(
    title="日志数据处理系统测试API",
    description="提供日志校验、分析、处理的测试接口",
    version="1.0.0"
)


class LogRecord(BaseModel):
    """日志记录模型"""
    timestamp: str
    level: str
    content: str


class ValidateRecordResponse(BaseModel):
    """单条记录校验响应"""
    is_valid: bool
    cleaned_data: Optional[dict] = None
    errors: Optional[List[str]] = None


class ValidateFileResponse(BaseModel):
    """文件校验响应"""
    valid_count: int
    invalid_count: int
    errors: List[dict]


class AnalyzeRequest(BaseModel):
    """分析请求模型"""
    records: List[dict]


class AnalyzeResponse(BaseModel):
    """分析响应模型"""
    total_records: int
    level_stats: dict
    hourly_stats: dict
    top_keywords: List[dict]


class ProcessResponse(BaseModel):
    """处理响应模型"""
    success: bool
    report_path: Optional[str] = None
    stats_path: Optional[str] = None
    message: str


obj_validator = LogValidator()
obj_analyzer = DataAnalyzer()
obj_processor = DataProcessor()


@app.post("/api/validate/record", response_model=ValidateRecordResponse)
async def validate_record(record: LogRecord):
    """
    校验单条日志记录
    
    - **timestamp**: 时间戳
    - **level**: 日志级别
    - **content**: 日志内容
    """
    dict_record = {
        'timestamp': record.timestamp,
        'level': record.level,
        'content': record.content
    }
    
    bool_valid, dict_cleaned, lst_errors = obj_validator.validate_record(dict_record)
    
    return ValidateRecordResponse(
        is_valid=bool_valid,
        cleaned_data=dict_cleaned if bool_valid else None,
        errors=lst_errors if not bool_valid else None
    )


@app.post("/api/validate/file", response_model=ValidateFileResponse)
async def validate_file(file: UploadFile = File(...)):
    """
    校验上传的日志文件
    
    支持 CSV 和 JSON 格式
    """
    str_filename = file.filename.lower()
    
    if not str_filename.endswith(('.csv', '.json')):
        raise HTTPException(status_code=400, detail="不支持的文件格式，请上传 CSV 或 JSON 文件")
    
    str_content = (await file.read()).decode('utf-8')
    
    with tempfile.NamedTemporaryFile(mode='w', suffix=os.path.splitext(str_filename)[1], delete=False, encoding='utf-8') as f:
        f.write(str_content)
        str_temp_path = f.name
    
    try:
        lst_valid, lst_invalid = obj_validator.validate_file(str_temp_path)
        
        return ValidateFileResponse(
            valid_count=len(lst_valid),
            invalid_count=len(lst_invalid),
            errors=lst_invalid
        )
    finally:
        if os.path.exists(str_temp_path):
            os.remove(str_temp_path)


@app.post("/api/analyze", response_model=AnalyzeResponse)
async def analyze_data(request: AnalyzeRequest):
    """
    分析日志数据
    
    - **records**: 日志记录列表
    """
    lst_records = request.records
    
    if not lst_records:
        raise HTTPException(status_code=400, detail="记录列表不能为空")
    
    dict_result = obj_analyzer.analyze_all(lst_records)
    
    return AnalyzeResponse(
        total_records=dict_result['total_records'],
        level_stats=dict_result['level_stats'],
        hourly_stats=dict_result['hourly_stats'],
        top_keywords=dict_result['top_keywords']
    )


@app.post("/api/process", response_model=ProcessResponse)
async def process_files():
    """
    执行完整处理流程
    
    触发数据处理流程，生成报告和统计数据
    """
    try:
        bool_success = obj_processor.process_files()
        
        if bool_success:
            str_report_path = os.path.join(PathConfig.str_output_dir, OutputConfig.str_report_filename)
            str_stats_path = os.path.join(PathConfig.str_output_dir, OutputConfig.str_stats_filename)
            
            return ProcessResponse(
                success=True,
                report_path=str_report_path,
                stats_path=str_stats_path,
                message="处理完成"
            )
        else:
            return ProcessResponse(
                success=False,
                message="处理失败，请检查输入目录是否有有效文件"
            )
    except Exception as e:
        return ProcessResponse(
            success=False,
            message=f"处理异常: {str(e)}"
        )


@app.get("/api/report")
async def get_report():
    """
    获取分析报告
    
    返回 Markdown 格式的分析报告
    """
    str_report_path = os.path.join(PathConfig.str_output_dir, OutputConfig.str_report_filename)
    
    if not os.path.exists(str_report_path):
        raise HTTPException(status_code=404, detail="报告文件不存在，请先执行处理流程")
    
    str_content = FileUtils.read_file_content(str_report_path)
    
    if str_content is None:
        raise HTTPException(status_code=500, detail="读取报告文件失败")
    
    return PlainTextResponse(content=str_content, media_type="text/markdown")


@app.get("/api/stats")
async def get_stats():
    """
    获取统计数据
    
    返回 JSON 格式的统计结果
    """
    str_stats_path = os.path.join(PathConfig.str_output_dir, OutputConfig.str_stats_filename)
    
    if not os.path.exists(str_stats_path):
        raise HTTPException(status_code=404, detail="统计数据文件不存在，请先执行处理流程")
    
    import json
    
    try:
        with open(str_stats_path, 'r', encoding='utf-8') as f:
            dict_stats = json.load(f)
        return JSONResponse(content=dict_stats)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"读取统计数据失败: {str(e)}")


@app.get("/api/health")
async def health_check():
    """健康检查接口"""
    return {"status": "healthy", "service": "log-data-processor-api"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
