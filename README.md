# Excel-to-Word Template Filler -- Word表格模板填报工具

将 Excel 数据自动填充到 Word 表格模板中的桌面应用工具。

## 功能特性

- **向导式操作**：4 步完成数据填充
  1. 选择 Word 模板和 Excel 数据文件夹
  2. 配置匹配规则
  3. 编辑 Excel 与 Word 表格的匹配关系
  4. 一键执行填充

- **智能匹配**：自动匹配名称相同的表格，支持手动调整

- **数据预览**：填充前可预览 Excel 数据和 Word 表格结构

- **导出功能**：支持将 Word 模板中的表格导出为 Excel 空表

- **跨平台**：支持 macOS 和 Windows

## 安装

### 方式一：直接下载

从 [Releases](https://github.com/henry33234424/word-table-filler/releases) 下载对应系统的安装包：
- macOS: `Word表格模板填报工具.app`
- Windows: `Word表格模板填报工具.exe`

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

1. 点击「选择 Word 模板」，选择需要填充的 .docx 文件
2. 点击「选择 Excel 文件夹」，选择包含数据的 Excel 文件夹

### 步骤 2：匹配规则

1. 配置 Word 表格路径的截取规则
2. 设置需要忽略的关键词

### 步骤 3：编辑匹配

1. 系统会自动匹配名称相同的 Word 表格和 Excel Sheet
2. 对于未匹配的表格，双击单元格手动编辑对应的 Excel 文件和 Sheet
3. 可使用搜索框快速定位表格
4. Windows 用户可使用 A+/A- 按钮调整表格显示大小

### 步骤 4：执行填充

1. 设置输出文件路径
2. 点击「开始填充」
3. 等待完成，查看填充结果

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
推送代码后在 Actions 页面手动触发
```

## 许可证

MIT License
