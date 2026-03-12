"""
模型下载与管理
- 检测模型是否已下载
- 管理模型缓存目录
- 支持自定义缓存目录
"""

import os
from pathlib import Path

MODEL_NAME = "BAAI/bge-base-zh-v1.5"
MODEL_SIZE_MB = 400  # 模型大小约 400MB


def get_model_cache_dir() -> Path:
    """获取模型缓存目录"""
    if os.name == 'nt':  # Windows
        base_dir = os.environ.get('LOCALAPPDATA', '')
        if not base_dir:
            base_dir = Path.home() / 'AppData' / 'Local'
        cache_dir = Path(base_dir) / 'WordTableFiller' / 'models'
    else:  # macOS / Linux
        cache_dir = Path.home() / '.cache' / 'WordTableFiller' / 'models'

    cache_dir.mkdir(parents=True, exist_ok=True)
    return cache_dir


def get_model_path() -> str:
    """
    获取模型路径

    如果本地有缓存，返回本地路径；否则返回模型名称让 sentence_transformers 自动下载
    """
    cache_dir = get_model_cache_dir()
    local_model_dir = cache_dir / MODEL_NAME.replace('/', '_')

    # 检查模型是否已下载
    if local_model_dir.exists() and (local_model_dir / 'config.json').exists():
        return str(local_model_dir)

    # 返回模型名，让 sentence_transformers 自动下载到默认位置
    # 同时设置环境变量让模型下载到我们的缓存目录
    os.environ['SENTENCE_TRANSFORMERS_HOME'] = str(cache_dir)

    return MODEL_NAME


def is_model_downloaded() -> bool:
    """检查模型是否已下载"""
    # 检查多个可能的缓存位置
    possible_locations = [
        # 我们的自定义缓存目录
        get_model_cache_dir() / MODEL_NAME.replace('/', '_'),
        # sentence_transformers 默认缓存
        Path.home() / '.cache' / 'torch' / 'sentence_transformers' / MODEL_NAME.replace('/', '_'),
        # huggingface hub 缓存（新版本的默认位置）
        Path.home() / '.cache' / 'huggingface' / 'hub' / f'models--{MODEL_NAME.replace("/", "--")}',
        # WordTableFiller 的 huggingface 风格缓存
        get_model_cache_dir() / f'models--{MODEL_NAME.replace("/", "--")}',
    ]

    for location in possible_locations:
        if location.exists():
            # huggingface hub 格式的目录结构不同，检查 snapshots 子目录
            if (location / 'snapshots').exists():
                return True
            # 传统格式检查 config.json
            if (location / 'config.json').exists():
                return True

    return False


def get_model_size_mb() -> int:
    """获取模型大小（MB）"""
    return MODEL_SIZE_MB


def get_model_name() -> str:
    """获取模型名称"""
    return MODEL_NAME
