# Claude CLI 模型切换工具

中文 | [English](README.md)

一个用于快速切换 Claude CLI 模型的命令行工具。

## 功能特性

- 支持通过名称或序号切换模型
- 自动读取和修改 Claude CLI 配置文件
- 详细的错误提示和帮助信息
- 跨平台支持（Windows、macOS、Linux）

## 安装与配置

### 1. 创建配置文件

在用户主目录下的 `.claude` 文件夹中创建 `mymodel.json` 文件：

```bash
# Windows
mkdir %USERPROFILE%\.claude
copy mymodel.json %USERPROFILE%\.claude\

# macOS/Linux
mkdir -p ~/.claude
cp mymodel.json ~/.claude/
```

### 2. 配置文件格式

```json
{
    "models": [
        {
            "name": "auto",
            "order": 1,
            "desc": "ark coding plan - 默认模型",
            "model": "ark-code-latest",
            "base_url": "https://ark.cn-beijing.volces.com/api/coding",
            "token": "sk-xxxx"
        },
        {
            "name": "glm",
            "order": 2,
            "desc": "GLM-5.1 模型",
            "model": "glm-5.1",
            "base_url": "https://api.example.com/glm",
            "token": "sk-glm-xxxx"
        },
        {
            "name": "doubao",
            "order": 3,
            "desc": "豆包 Seed 2.0 Pro",
            "model": "doubao-seed-2.0-pro",
            "base_url": "https://api.example.com/doubao",
            "token": "sk-doubao-xxxx"
        }
    ]
}
```

**字段说明：**
- `name`: 模型名称（必填，至少 name 或 order 有一个）
- `order`: 模型序号（必填，至少 name 或 order 有一个）
- `desc`: 模型描述（可选）
- `model`: Claude CLI 模型名称（可选）
- `base_url`: API 基础地址（可选）
- `token`: API 令牌（可选）

## 使用方法

### 命令格式

```bash
ccl [选项] [输入]
```

### 选项说明

| 选项 | 说明 | 示例 |
|------|------|------|
| `-n <name>` | 根据名称切换模型 | `ccl -n glm` |
| `-o <order>` | 根据序号切换模型 | `ccl -o 2` |
| `<input>` | 直接输入名称或序号 | `ccl glm` 或 `ccl 2` |

### 使用示例

```bash
# 根据序号切换模型
ccl 1

# 根据名称切换模型
ccl glm

# 使用选项切换
ccl -n doubao
ccl -o 3
```

### 输出示例

```
Successfully switched to model: auto
Description: ark coding plan - default model
Changes made:
  - ANTHROPIC_MODEL: -> ark-code-latest
  - ANTHROPIC_BASE_URL: -> https://ark.cn-beijing.volces.com/api/coding
  - ANTHROPIC_AUTH_TOKEN: -> ***
```

### 配置文件映射说明

本工具的配置文件 `mymodel.json` 中的字段会映射到 Claude CLI 的 `settings.json` 文件：

| mymodel.json 字段 | settings.json 字段 |
|------------------|-------------------|
| `model` | `env.ANTHROPIC_MODEL` |
| `base_url` | `env.ANTHROPIC_BASE_URL` |
| `token` | `env.ANTHROPIC_AUTH_TOKEN` |

Claude CLI 的 `settings.json` 文件格式如下：
```json
{
  "env": {
    "ANTHROPIC_AUTH_TOKEN": "sk-xxxxxxx",
    "ANTHROPIC_BASE_URL": "https://ark.cn-beijing.volces.com/api/coding",
    "ANTHROPIC_MODEL": "ark-code-latest"
  }
}
```

## 打包成可执行文件

### 安装依赖

```bash
# 使用 requirements.txt 安装（推荐）
pip install -r requirements.txt

# 或者直接安装
pip install pyinstaller
```

### 打包命令

```bash
# Windows
pyinstaller --onefile --name ccl --add-data "locales;locales" ccl.py

# macOS/Linux
pyinstaller --onefile --name ccl --add-data "locales:locales" ccl.py
```

**注意：** `--add-data` 参数确保国际化资源文件被包含到可执行文件中。格式为 `源路径;目标路径`（Windows）或 `源路径:目标路径`（macOS/Linux）。

### 添加到系统路径

**Windows：**
1. 将生成的 `ccl.exe` 复制到某个目录（如 `C:\tools\`）
2. 将该目录添加到系统环境变量 `PATH`

**macOS/Linux：**
```bash
cp dist/ccl /usr/local/bin/
chmod +x /usr/local/bin/ccl
```

## 异常处理

### 错误场景

1. **配置文件不存在**
   ```
   Error: Config file does not exist: C:\Users\用户名\.claude\mymodel.json
   ```

2. **配置文件格式错误**
   ```
   Error: Config file missing models array
   ```

3. **模型名称或序号不存在**
   ```
   Error: No matching model found
   Available models:
     - Name: auto, Order: 1, Description: ark coding plan - default model
   ```

4. **配置文件内容重复**
   ```
   Error: Config validation failed - duplicate name found: auto
   ```

## 项目结构

```
ccl/
├── ccl.py              # 主程序
├── mymodel.json        # 模型配置示例
├── requirements.txt    # 依赖管理文件
├── README.md           # 英文文档
├── README_zh.md        # 中文文档
├── LICENSE             # MIT 许可证
├── .gitignore         # Git 忽略规则
└── locales/           # 国际化资源目录
    ├── en.json        # 英文翻译
    └── zh.json        # 中文翻译
```

## 许可证

Apache License 2.0 License