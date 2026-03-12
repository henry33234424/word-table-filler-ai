"""
AI 语义匹配模块
- 使用 bge-base-zh-v1.5 模型进行语义匹配
- 按一级科目分组匹配
- 贪婪一对一匹配算法
"""

import os
import numpy as np
from typing import List, Tuple, Dict, Optional, Callable
import threading
from collections import defaultdict

# 延迟导入，避免启动时加载
_model = None
_model_lock = threading.Lock()

# 匹配阈值（固定值）
THRESHOLD_AUTO = 0.85      # 自动匹配阈值
THRESHOLD_SUGGEST = 0.70   # 建议匹配阈值


def get_model():
    """懒加载模型（线程安全）"""
    global _model
    if _model is None:
        with _model_lock:
            if _model is None:
                from sentence_transformers import SentenceTransformer
                from .model_manager import get_model_path
                model_path = get_model_path()
                _model = SentenceTransformer(model_path)
    return _model


def preload_model(callback: Optional[Callable] = None):
    """
    预加载模型（用于后台线程）

    参数:
        callback: 加载完成后的回调函数
    """
    def load():
        get_model()
        if callback:
            callback()

    thread = threading.Thread(target=load, daemon=True)
    thread.start()
    return thread


def compute_similarity(word_texts: List[str],
                       excel_texts: List[str]) -> np.ndarray:
    """
    计算相似度矩阵

    参数:
        word_texts: Word 表格名称列表
        excel_texts: Excel 路径列表

    返回:
        similarity_matrix: shape (len(word_texts), len(excel_texts))
    """
    model = get_model()

    # 编码
    word_vectors = model.encode(word_texts, normalize_embeddings=True, show_progress_bar=False)
    excel_vectors = model.encode(excel_texts, normalize_embeddings=True, show_progress_bar=False)

    # 计算余弦相似度
    similarity_matrix = np.dot(word_vectors, excel_vectors.T)

    return similarity_matrix


def match_one_to_one(sim_matrix: np.ndarray,
                     auto_threshold: float = THRESHOLD_AUTO,
                     suggest_threshold: float = THRESHOLD_SUGGEST
                     ) -> List[Tuple[int, int, float, str]]:
    """
    贪婪一对一匹配

    返回: [(word_idx, excel_idx, score, status), ...]
    """
    n_word, n_excel = sim_matrix.shape

    # 创建所有可能的配对
    pairs = []
    for i in range(n_word):
        for j in range(n_excel):
            pairs.append((i, j, sim_matrix[i, j]))

    # 按相似度降序排序
    pairs.sort(key=lambda x: x[2], reverse=True)

    # 贪婪匹配
    matched_word = set()
    matched_excel = set()
    results = []

    for wi, ei, score in pairs:
        if wi in matched_word or ei in matched_excel:
            continue

        if score >= suggest_threshold:
            if score >= auto_threshold:
                status = '自动匹配'
            else:
                status = '建议匹配'
            results.append((wi, ei, score, status))
            matched_word.add(wi)
            matched_excel.add(ei)

    return results


def extract_match_name(word_path: str) -> str:
    """从 Word 表格路径中提取用于匹配的名称"""
    parts = word_path.split('/')
    if len(parts) >= 2:
        return '/'.join(parts[-2:])  # 取最后两级
    return parts[-1]


def extract_excel_name(file_name: str, sheet_name: str) -> str:
    """从 Excel 信息中提取匹配名称"""
    file_base = os.path.splitext(file_name)[0]
    return f"{file_base}/{sheet_name}"


def generate_ai_mapping(word_tables: List[Tuple[int, str]],
                        excel_sheets: List[Tuple[str, str]],
                        progress_callback: Optional[Callable[[int, int, str], None]] = None
                        ) -> List[Dict]:
    """
    生成 AI 语义匹配映射表

    参数:
        word_tables: [(序号, 完整路径), ...]
        excel_sheets: [(文件名, Sheet名), ...]
        progress_callback: 进度回调 (current, total, message)

    返回:
        mapping_data: [{序号, Word表格路径, Excel文件名, Sheet名, 匹配分数, 匹配状态}, ...]
    """
    if progress_callback:
        progress_callback(0, 100, "加载 AI 模型...")

    # 确保模型已加载
    get_model()

    if progress_callback:
        progress_callback(10, 100, "准备数据...")

    # 准备 Word 数据
    word_data = []
    for idx, path in word_tables:
        first_level = path.split('/')[0] if '/' in path else path
        match_name = extract_match_name(path)
        word_data.append({
            'idx': idx,
            'full_path': path,
            'first_level': first_level,
            'match_name': match_name
        })

    # 准备 Excel 数据
    excel_data = []
    for file_name, sheet_name in excel_sheets:
        file_base = os.path.splitext(file_name)[0]
        match_name = extract_excel_name(file_name, sheet_name)
        excel_data.append({
            'file_name': file_name,
            'sheet_name': sheet_name,
            'first_level': file_base,
            'match_name': match_name
        })

    if progress_callback:
        progress_callback(20, 100, "进行 AI 语义匹配...")

    # 按一级科目分组匹配
    results = _grouped_matching(word_data, excel_data, progress_callback)

    if progress_callback:
        progress_callback(100, 100, "匹配完成")

    return results


def _grouped_matching(word_data: List[Dict],
                      excel_data: List[Dict],
                      progress_callback: Optional[Callable] = None) -> List[Dict]:
    """分组匹配逻辑"""

    # 按一级科目分组
    word_by_level = defaultdict(list)
    for w in word_data:
        word_by_level[w['first_level']].append(w)

    excel_by_level = defaultdict(list)
    for e in excel_data:
        excel_by_level[e['first_level']].append(e)

    results = []
    used_excel = set()

    total_groups = len(word_by_level)
    current_group = 0

    for word_level, word_list in word_by_level.items():
        current_group += 1
        if progress_callback:
            progress = 20 + int(70 * current_group / total_groups)
            progress_callback(progress, 100, f"匹配: {word_level[:20]}...")

        # 找对应的 Excel 组（精确匹配或模糊匹配）
        excel_list = []

        # 先尝试精确匹配
        if word_level in excel_by_level:
            excel_list = [e for e in excel_by_level[word_level]
                         if (e['file_name'], e['sheet_name']) not in used_excel]

        # 模糊匹配一级科目
        if not excel_list:
            for excel_level, elist in excel_by_level.items():
                if word_level in excel_level or excel_level in word_level:
                    excel_list.extend([e for e in elist
                                      if (e['file_name'], e['sheet_name']) not in used_excel])

        # 如果还是没有对应的 Excel 组，直接留空（不使用其他组的 Excel）
        if not excel_list:
            for w in word_list:
                results.append({
                    '序号': w['idx'],
                    'Word表格路径': w['full_path'],
                    'Excel文件名': '',
                    'Sheet名': '',
                    '匹配分数': 0,
                    '匹配状态': '无对应Excel'
                })
            continue

        # 计算相似度
        word_texts = [w['match_name'] for w in word_list]
        excel_texts = [e['match_name'] for e in excel_list]

        sim_matrix = compute_similarity(word_texts, excel_texts)

        # 一对一匹配
        matches = match_one_to_one(sim_matrix, THRESHOLD_AUTO, THRESHOLD_SUGGEST)

        # 构建匹配结果映射
        match_map = {wi: (ei, score, status) for wi, ei, score, status in matches}

        for i, w in enumerate(word_list):
            if i in match_map:
                ei, score, status = match_map[i]
                e = excel_list[ei]
                used_excel.add((e['file_name'], e['sheet_name']))

                results.append({
                    '序号': w['idx'],
                    'Word表格路径': w['full_path'],
                    'Excel文件名': e['file_name'],
                    'Sheet名': e['sheet_name'],
                    '匹配分数': round(float(score), 3),
                    '匹配状态': status
                })
            else:
                # 未匹配
                best_j = int(np.argmax(sim_matrix[i]))
                best_score = float(sim_matrix[i, best_j])

                results.append({
                    '序号': w['idx'],
                    'Word表格路径': w['full_path'],
                    'Excel文件名': '',
                    'Sheet名': '',
                    '匹配分数': round(best_score, 3),
                    '匹配状态': '未匹配'
                })

    # 按序号排序
    results.sort(key=lambda x: x['序号'])

    return results


def get_matching_stats(mapping_data: List[Dict]) -> Dict[str, int]:
    """
    获取匹配统计

    返回:
        {'auto': 自动匹配数, 'suggest': 建议匹配数, 'unmatched': 未匹配数, 'no_excel': 无对应Excel数, 'total': 总数}
    """
    stats = {'auto': 0, 'suggest': 0, 'unmatched': 0, 'no_excel': 0, 'total': len(mapping_data)}

    for item in mapping_data:
        status = item.get('匹配状态', '')
        if status == '自动匹配':
            stats['auto'] += 1
        elif status == '建议匹配':
            stats['suggest'] += 1
        elif status == '无对应Excel':
            stats['no_excel'] += 1
        else:
            stats['unmatched'] += 1

    return stats
