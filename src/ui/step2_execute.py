"""
步骤 2：AI 匹配 + 执行填充
- AI 语义匹配
- 显示匹配统计
- 执行填充
- 显示结果
"""

import customtkinter as ctk
from tkinter import messagebox
import threading
import subprocess
import platform
import os

from ..core.filler import DocumentFiller
from ..core.mapping import get_word_tables, get_excel_sheets
from ..core.ai_matcher import generate_ai_mapping, get_matching_stats
from ..core.model_manager import is_model_downloaded, get_model_size_mb


class Step2ExecuteFrame(ctk.CTkFrame):
    """步骤 2：AI 匹配 + 执行填充"""

    def __init__(self, master, wizard, **kwargs):
        super().__init__(master, **kwargs)
        self.wizard = wizard
        self.configure(fg_color="transparent")
        self.is_running = False
        self.is_complete = False
        self.mapping_data = []

        self._create_widgets()

    def _create_widgets(self):
        """创建组件"""
        # 主要内容区域（可滚动）
        self.content = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.content.pack(fill="both", expand=True, padx=50)

        # 标题
        self.title_label = ctk.CTkLabel(
            self.content,
            text="准备开始",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        self.title_label.pack(pady=(20, 10))

        # 摘要信息
        self.summary_frame = ctk.CTkFrame(self.content)
        self.summary_frame.pack(fill="x", pady=10)

        self.summary_label = ctk.CTkLabel(
            self.summary_frame,
            text="",
            font=ctk.CTkFont(size=12),
            justify="left",
            anchor="w"
        )
        self.summary_label.pack(padx=20, pady=15, fill="x")

        # 进度条区域
        self.progress_frame = ctk.CTkFrame(self.content, fg_color="transparent")
        self.progress_frame.pack(fill="x", pady=20)

        self.progress_label = ctk.CTkLabel(
            self.progress_frame,
            text="",
            font=ctk.CTkFont(size=12)
        )
        self.progress_label.pack(anchor="w")

        self.progress_bar = ctk.CTkProgressBar(self.progress_frame, width=600)
        self.progress_bar.pack(fill="x", pady=5)
        self.progress_bar.set(0)

        # 匹配统计区域（初始隐藏）
        self.stats_frame = ctk.CTkFrame(self.content)

        self.stats_title = ctk.CTkLabel(
            self.stats_frame,
            text="AI 匹配统计",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.stats_title.pack(anchor="w", padx=15, pady=(10, 5))

        self.stats_label = ctk.CTkLabel(
            self.stats_frame,
            text="",
            font=ctk.CTkFont(size=12),
            justify="left",
            anchor="w"
        )
        self.stats_label.pack(padx=15, pady=(0, 10), fill="x")

        # 按钮区域
        self.result_frame = ctk.CTkFrame(self.content, fg_color="transparent")
        self.result_frame.pack(fill="x", pady=10)

        # 开始按钮
        self.start_button = ctk.CTkButton(
            self.result_frame,
            text="开始执行",
            command=self._start_execution,
            width=150,
            height=40,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.start_button.pack(pady=10)

        # 完成后的操作按钮（初始隐藏）
        self.action_frame = ctk.CTkFrame(self.result_frame, fg_color="transparent")

        self.open_file_btn = ctk.CTkButton(
            self.action_frame,
            text="打开文件",
            command=self._open_output_file,
            width=120
        )
        self.open_file_btn.pack(side="left", padx=10)

        self.open_folder_btn = ctk.CTkButton(
            self.action_frame,
            text="打开所在文件夹",
            command=self._open_output_folder,
            width=140
        )
        self.open_folder_btn.pack(side="left", padx=10)

        # 日志区域
        self.log_frame = ctk.CTkFrame(self.content)
        self.log_frame.pack(fill="both", expand=True, pady=(0, 10))

        ctk.CTkLabel(
            self.log_frame,
            text="执行日志：",
            font=ctk.CTkFont(size=12)
        ).pack(anchor="w", padx=10, pady=(10, 0))

        self.log_text = ctk.CTkTextbox(self.log_frame, height=200)
        self.log_text.pack(fill="both", expand=True, padx=10, pady=10)

    def on_show(self):
        """显示时调用"""
        self._update_summary()
        self.wizard.set_next_enabled(False)
        self.wizard.prev_button.configure(state="disabled" if self.is_running else "normal")

        if not self.is_complete:
            self.progress_bar.set(0)
            self.log_text.delete("1.0", "end")
            self.stats_frame.pack_forget()
            self.action_frame.pack_forget()
            self.start_button.configure(state="normal", text="开始执行")
            self.start_button.pack(pady=10)
            self.title_label.configure(text="准备开始")

    def _update_summary(self):
        """更新摘要信息"""
        state = self.wizard.state
        docx_path = state.get('docx_path', '')
        excel_folder = state.get('excel_folder', '')
        output_path = state.get('output_path', '')
        excel_mode = state.get('excel_mode', 'folder')
        data_start_row = state.get('data_start_row', 1)
        data_start_col = state.get('data_start_col', 1)

        excel_label = "Excel 数据源" if excel_mode == 'single' else "Excel 文件夹"

        # 检查模型状态
        model_downloaded = is_model_downloaded()
        model_status = "已就绪" if model_downloaded else f"需下载（约 {get_model_size_mb()} MB）"

        summary = (
            f"Word 模板：{os.path.basename(docx_path)}\n"
            f"{excel_label}：{os.path.basename(excel_folder)}\n"
            f"输出文件：{os.path.basename(output_path)}\n"
            f"数据区域：从第 {data_start_row} 行、第 {data_start_col} 列开始\n"
            f"\n"
            f"AI 模型：{model_status}"
        )

        self.summary_label.configure(text=summary)

    def _log(self, message):
        """添加日志"""
        self.log_text.insert("end", message + "\n")
        self.log_text.see("end")

    def _start_execution(self):
        """开始执行"""
        if self.is_running:
            return

        self.is_running = True
        self.is_complete = False
        self.start_button.configure(state="disabled", text="正在执行...")
        self.log_text.delete("1.0", "end")
        self.progress_bar.set(0)
        self.stats_frame.pack_forget()

        # 禁用上一步按钮
        self.wizard.prev_button.configure(state="disabled")

        # 在后台线程执行
        threading.Thread(target=self._do_execution, daemon=True).start()

    def _do_execution(self):
        """执行匹配和填充（后台线程）"""
        try:
            state = self.wizard.state
            docx_path = state['docx_path']
            excel_folder = state['excel_folder']
            output_path = state['output_path']
            use_color_filter = state.get('use_color_filter', True)
            data_start_row = state.get('data_start_row', 1)
            data_start_col = state.get('data_start_col', 1)
            excel_mode = state.get('excel_mode', 'folder')
            single_file_mode = (excel_mode == 'single')

            # ===== 阶段 1：加载数据 =====
            self.after(0, lambda: self._update_progress(0.05, "正在读取 Word 模板..."))
            self.after(0, lambda: self._log("读取 Word 模板..."))

            word_tables = get_word_tables(docx_path)
            self.after(0, lambda: self._log(f"  找到 {len(word_tables)} 个表格"))

            self.after(0, lambda: self._update_progress(0.10, "正在读取 Excel 数据..."))
            self.after(0, lambda: self._log("读取 Excel 数据..."))

            excel_sheets = get_excel_sheets(excel_folder, use_color_filter=use_color_filter)
            self.after(0, lambda: self._log(f"  找到 {len(excel_sheets)} 个工作表"))

            # ===== 阶段 2：AI 匹配 =====
            def ai_progress_callback(current, total, message):
                # 映射到 10% - 50%
                progress = 0.10 + 0.40 * (current / total)
                self.after(0, lambda p=progress, m=message: self._update_progress(p, m))
                if "加载" in message or "匹配" in message:
                    self.after(0, lambda m=message: self._log(m))

            self.after(0, lambda: self._log(""))
            self.after(0, lambda: self._log("开始 AI 语义匹配..."))

            mapping_data = generate_ai_mapping(
                word_tables,
                excel_sheets,
                progress_callback=ai_progress_callback
            )
            self.mapping_data = mapping_data

            # 获取匹配统计
            stats = get_matching_stats(mapping_data)
            self.after(0, lambda s=stats: self._show_matching_stats(s))

            # 获取有效映射（只取已匹配的）
            valid_mappings = [
                (item['Word表格路径'], item['Excel文件名'], item['Sheet名'])
                for item in mapping_data
                if item['Excel文件名'] and item['Sheet名']
            ]

            self.after(0, lambda: self._log(f""))
            self.after(0, lambda: self._log(f"匹配完成：{len(valid_mappings)} 个表格将被填充"))

            if not valid_mappings:
                self.after(0, lambda: self._on_no_matches())
                return

            # ===== 阶段 3：执行填充 =====
            self.after(0, lambda: self._update_progress(0.55, "正在准备填充..."))
            self.after(0, lambda: self._log(""))
            self.after(0, lambda: self._log("开始填充表格..."))

            filler = DocumentFiller(
                docx_path, excel_folder, output_path,
                data_start_row=data_start_row,
                data_start_col=data_start_col,
                single_file_mode=single_file_mode
            )
            filler.prepare()

            # 填充进度回调
            def fill_progress_callback(current, total, message):
                # 映射到 55% - 95%
                progress = 0.55 + 0.40 * (current / total)
                self.after(0, lambda p=progress, m=message: self._update_progress(p, m))

            result = filler.fill(valid_mappings, fill_progress_callback)

            # 保存
            self.after(0, lambda: self._update_progress(0.98, "正在保存文件..."))
            output_file = filler.save()
            filler.cleanup()

            self.after(0, lambda: self._on_complete(result, output_file, stats))

        except Exception as e:
            import traceback
            error_detail = traceback.format_exc()
            self.after(0, lambda: self._on_error(str(e), error_detail))

    def _update_progress(self, progress, message):
        """更新进度"""
        self.progress_bar.set(progress)
        self.progress_label.configure(text=message)

    def _show_matching_stats(self, stats):
        """显示匹配统计"""
        stats_text = (
            f"  自动匹配（≥0.85）：{stats['auto']} 个\n"
            f"  建议匹配（0.70-0.85）：{stats['suggest']} 个\n"
            f"  未匹配（<0.70）：{stats['unmatched']} 个\n"
            f"  无对应Excel：{stats.get('no_excel', 0)} 个\n"
            f"  总计：{stats['total']} 个表格"
        )
        self.stats_label.configure(text=stats_text)
        self.stats_frame.pack(fill="x", pady=10, after=self.summary_frame)

    def _on_no_matches(self):
        """没有匹配结果"""
        self.is_running = False
        self.title_label.configure(text="无法填充")
        self.start_button.configure(state="normal", text="重试")
        self.wizard.prev_button.configure(state="normal")

        self._log("")
        self._log("没有找到匹配的表格，请检查：")
        self._log("  1. Word 模板中是否有表格")
        self._log("  2. Excel 文件是否包含对应数据")
        self._log("  3. 文件命名是否能够匹配")

        messagebox.showwarning("提示", "没有找到匹配的表格，无法执行填充。")

    def _on_complete(self, result, output_file, stats):
        """执行完成"""
        self.is_running = False
        self.is_complete = True

        self.progress_bar.set(1)
        self.title_label.configure(text="填充完成！")
        self.start_button.pack_forget()
        self.action_frame.pack(pady=10)

        self.wizard.prev_button.configure(state="normal")
        self.wizard.set_next_enabled(True)

        # 显示结果
        self._log("")
        self._log("=" * 50)
        self._log("执行完成！")
        self._log(f"  AI 匹配：自动 {stats['auto']} + 建议 {stats['suggest']} = {stats['auto'] + stats['suggest']} 个")
        self._log(f"  未匹配：{stats['unmatched']} 个 | 无对应Excel：{stats.get('no_excel', 0)} 个")
        self._log(f"  填充成功：{result['success']} 个表格")
        self._log(f"  填充失败：{result['failed']} 个")
        self._log(f"  共填充：{result['total_filled']} 个单元格")

        if result['total_added'] > 0:
            self._log(f"  共增加：{result['total_added']} 行")
        if result['total_removed'] > 0:
            self._log(f"  共删除：{result['total_removed']} 行")

        # 显示错误
        if result['errors']:
            self._log("")
            self._log("错误列表：")
            for word_path, error_msg in result['errors']:
                self._log(f"  ✗ {word_path}: {error_msg}")

        # 显示空标题警告
        if result['empty_headers']:
            self._log("")
            self._log("以下表格的标题行存在空单元格，请手工补充：")
            for word_path, empty_cells in result['empty_headers']:
                positions = [f"第{r}行第{c}列" for r, c in empty_cells]
                self._log(f"  • {word_path}")
                self._log(f"    空单元格: {', '.join(positions)}")

        self._log("")
        self._log(f"输出文件: {output_file}")

        self.output_file = output_file

    def _on_error(self, error_msg, error_detail=""):
        """执行出错"""
        self.is_running = False
        self.title_label.configure(text="执行失败")
        self.start_button.configure(state="normal", text="重试")
        self.wizard.prev_button.configure(state="normal")

        self._log("")
        self._log(f"错误: {error_msg}")
        if error_detail:
            self._log("")
            self._log("详细信息:")
            self._log(error_detail)

        messagebox.showerror("错误", f"执行失败：{error_msg}")

    def _open_output_file(self):
        """打开输出文件"""
        if hasattr(self, 'output_file') and os.path.exists(self.output_file):
            if platform.system() == 'Darwin':
                subprocess.run(['open', self.output_file])
            elif platform.system() == 'Windows':
                os.startfile(self.output_file)
            else:
                subprocess.run(['xdg-open', self.output_file])

    def _open_output_folder(self):
        """打开输出文件夹"""
        if hasattr(self, 'output_file'):
            folder = os.path.dirname(self.output_file)
            if os.path.exists(folder):
                if platform.system() == 'Darwin':
                    subprocess.run(['open', folder])
                elif platform.system() == 'Windows':
                    os.startfile(folder)
                else:
                    subprocess.run(['xdg-open', folder])

    def validate(self):
        """验证"""
        return True

    def save_state(self):
        """保存状态"""
        pass
