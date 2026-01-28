# Excel-to-Word Template Filler -- Word表格模板填报工具

将 Excel 数据自动填充到 Word 表格模板中的桌面应用工具。

## 功能特性

- **向导式操作**：4 步完成数据填充
  1. 选择文件：选择 Word 模板、Excel 数据源、输出路径
  2. 匹配规则：配置 Word 表格路径截取规则和忽略关键词
  3. 编辑匹配：查看和调整 Word 表格与 Excel Sheet 的对应关系
  4. 执行填充：一键填充并查看结果

- **灵活的数据源**：支持多个 Excel 文件（文件夹模式）或单个工作簿（多 Sheet 模式）

- **智能匹配**：自动匹配名称相同的表格，支持手动调整

- **数据预览**：填充前可预览 Excel 数据和 Word 表格结构

- **导出功能**：支持将 Word 模板中的表格导出为 Excel 空表

- **跨平台**：支持 macOS 和 Windows

## 安装

### 方式一：直接下载

从 [Releases](https://github.com/henry33234424/word-table-filler/releases) 下载对应系统的安装包：
- macOS: `Word表格模板填报工具.app`
- Windows: `WordTemplateFiller-Windows.zip`（解压后运行 `WordTemplateFiller.exe`）

### 方式二：从源码运行

```bash
# 克隆仓库
git clone https://github.com/henry33234424/word-table-filler.git
cd word-table-filler

# 安装依赖
pip install -r requirements.txt

# 运行
python src/main.py
```

## 使用说明

### 步骤 1：选择文件

1. 选择 Word 模板文件（.docx）
2. 选择 Excel 数据源：
   - 多文件模式：选择包含多个 Excel 文件的文件夹
   - 单文件模式：选择一个包含多个 Sheet 的 Excel 工作簿
3. 设置输出文件路径
4. 可选：配置工作表筛选（绿色标签优先或所有 Sheet）
5. 可选：设置 Excel 数据区域起始位置

附加功能：可将 Word 模板中的表格导出为 Excel 空表，用于准备数据

### 步骤 2：匹配规则

1. 配置 Word 表格路径的截取规则（从第几级开始、截取几级）
2. 设置需要忽略的关键词（如"合计"等不需要填充的表格）

### 步骤 3：编辑匹配

1. 系统会自动匹配名称相同的 Word 表格和 Excel Sheet
2. 对于未匹配的表格，双击单元格手动选择对应的 Excel 文件和 Sheet
3. 可使用搜索框快速定位表格
4. 可按匹配状态筛选（全部/已匹配/未匹配）
5. Windows 用户可使用 A+/A- 按钮调整表格显示大小

### 步骤 4：执行填充

1. 确认填充信息
2. 点击「开始填充」
3. 查看执行日志和填充结果
4. 完成后可直接打开文件或所在文件夹

## 开发

### 项目结构

```
word-table-filler/
├── src/
│   ├── core/          # 核心逻辑
│   ├── ui/            # 界面组件
│   └── utils/         # 工具函数
├── resources/         # 资源文件
└── scripts/           # 打包脚本
```

### 打包

```bash
# macOS
python build.py

# Windows (通过 GitHub Actions)
推送 tag 自动触发，或在 Actions 页面手动触发
```

## 许可证

MIT License
