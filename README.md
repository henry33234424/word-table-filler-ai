# Word 财务报表填充工具

将 Excel 数据自动填充到 Word 财务报表模板中的桌面应用工具。

## 功能特性

- **向导式操作**：3 步完成数据填充
  1. 选择 Word 模板和 Excel 数据文件夹
  2. 编辑 Excel 与 Word 表格的映射关系
  3. 一键执行填充

- **智能映射**：自动匹配名称相同的表格，支持手动调整

- **数据预览**：填充前可预览 Excel 数据和 Word 表格结构

- **跨平台**：支持 macOS 和 Windows

## 安装

### 方式一：直接下载

从 [Releases](https://github.com/yourname/word_table_filler/releases) 下载对应系统的安装包：
- macOS: `财务报表填充工具.app`
- Windows: `财务报表填充工具.exe`

### 方式二：从源码运行

```bash
# 克隆仓库
git clone https://github.com/yourname/word_table_filler.git
cd word_table_filler

# 安装依赖
pip install -r requirements.txt

# 运行
python src/main.py
```

## 使用说明

### 步骤 1：选择文件

1. 点击「选择 Word 模板」，选择需要填充的 .docx 文件
2. 点击「选择 Excel 文件夹」，选择包含数据的 Excel 文件夹

### 步骤 2：编辑映射

1. 系统会自动匹配名称相同的 Word 表格和 Excel Sheet
2. 对于未匹配的表格，点击下拉框手动选择对应的 Excel 文件和 Sheet
3. 可使用搜索框快速定位表格
4. 点击「预览」查看数据内容

### 步骤 3：执行填充

1. 设置输出文件路径
2. 点击「开始填充」
3. 等待完成，查看填充结果

## 开发

### 项目结构

```
word_table_filler/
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
./scripts/build_mac.sh

# Windows
scripts\build_windows.bat
```

## 许可证

MIT License
