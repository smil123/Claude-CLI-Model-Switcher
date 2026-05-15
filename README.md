# Claude CLI Model Switcher

[中文文档](README_zh.md) | English

A command-line tool to quickly switch between different Claude CLI models.

## Features

- Switch models by name or order number
- Automatically read and modify Claude CLI configuration files
- Detailed error messages and help information
- Cross-platform support (Windows, macOS, Linux)

## Installation and Configuration

### 1. Create Configuration File

Create a `mymodel.json` file in the `.claude` folder under your home directory:

```bash
# Windows
mkdir %USERPROFILE%\.claude
copy mymodel.json %USERPROFILE%\.claude\

# macOS/Linux
mkdir -p ~/.claude
cp mymodel.json ~/.claude/
```

### 2. Configuration File Format

```json
{
    "models": [
        {
            "name": "auto",
            "order": 1,
            "desc": "ark coding plan - default model",
            "model": "ark-code-latest",
            "base_url": "https://ark.cn-beijing.volces.com/api/coding",
            "token": "sk-xxxx"
        },
        {
            "name": "glm",
            "order": 2,
            "desc": "GLM-5.1 model",
            "model": "glm-5.1",
            "base_url": "https://api.example.com/glm",
            "token": "sk-glm-xxxx"
        },
        {
            "name": "doubao",
            "order": 3,
            "desc": "Doubao Seed 2.0 Pro",
            "model": "doubao-seed-2.0-pro",
            "base_url": "https://api.example.com/doubao",
            "token": "sk-doubao-xxxx"
        }
    ]
}
```

**Field Description:**
- `name`: Model name (required, at least one of name or order)
- `order`: Model order number (required, at least one of name or order)
- `desc`: Model description (optional)
- `model`: Claude CLI model name (optional)
- `base_url`: API base URL (optional)
- `token`: API token (optional)

## Usage

### Command Format

```bash
ccl [options] [input]
```

### Options

| Option | Description | Example |
|--------|-------------|---------|
| `-n <name>` | Switch model by name | `ccl -n glm` |
| `-o <order>` | Switch model by order | `ccl -o 2` |
| `<input>` | Direct input name or order | `ccl glm` or `ccl 2` |

### Usage Examples

```bash
# Switch model by order
ccl 1

# Switch model by name
ccl glm

# Switch using options
ccl -n doubao
ccl -o 3
```

### Output Example

```
Successfully switched to model: auto
Description: ark coding plan - default model
Changes made:
  - ANTHROPIC_MODEL: -> ark-code-latest
  - ANTHROPIC_BASE_URL: -> https://ark.cn-beijing.volces.com/api/coding
  - ANTHROPIC_AUTH_TOKEN: -> ***
```

### Configuration File Mapping

Fields in `mymodel.json` are mapped to Claude CLI's `settings.json` file:

| mymodel.json Field | settings.json Field |
|-------------------|---------------------|
| `model` | `env.ANTHROPIC_MODEL` |
| `base_url` | `env.ANTHROPIC_BASE_URL` |
| `token` | `env.ANTHROPIC_AUTH_TOKEN` |

Claude CLI `settings.json` file format:
```json
{
  "env": {
    "ANTHROPIC_AUTH_TOKEN": "sk-xxxxxxx",
    "ANTHROPIC_BASE_URL": "https://ark.cn-beijing.volces.com/api/coding",
    "ANTHROPIC_MODEL": "ark-code-latest"
  }
}
```

## Building Executable

### Install Dependencies

```bash
# Install using requirements.txt (recommended)
pip install -r requirements.txt

# Or install directly
pip install pyinstaller
```

### Build Command

```bash
# Windows
pyinstaller --onefile --name ccl --add-data "locales;locales" ccl.py

# macOS/Linux
pyinstaller --onefile --name ccl --add-data "locales:locales" ccl.py
```

**Note:** The `--add-data` flag ensures that the internationalization resource files are included in the executable. The format is `source;destination` for Windows and `source:destination` for macOS/Linux.

### Add to System Path

**Windows:**
1. Copy the generated `ccl.exe` to a directory (e.g., `C:\tools\`)
2. Add that directory to the system environment variable `PATH`

**macOS/Linux:**
```bash
cp dist/ccl /usr/local/bin/
chmod +x /usr/local/bin/ccl
```

## Error Handling

### Error Scenarios

1. **Config file does not exist**
   ```
   Error: Config file does not exist: C:\Users\username\.claude\mymodel.json
   ```

2. **Invalid config file format**
   ```
   Error: Config file missing models array
   ```

3. **Model name or order does not exist**
   ```
   Error: No matching model found
   Available models:
     - Name: auto, Order: 1, Description: ark coding plan - default model
   ```

4. **Duplicate configuration**
   ```
   Error: Config validation failed - duplicate name found: auto
   ```

## Project Structure

```
ccl/
├── ccl.py              # Main program
├── mymodel.json        # Model configuration example
├── requirements.txt    # Dependencies
├── README.md           # English documentation
├── README_zh.md        # Chinese documentation
├── LICENSE             # MIT License
├── .gitignore         # Git ignore rules
└── locales/           # Internationalization resources
    ├── en.json        # English messages
    └── zh.json        # Chinese messages
```

## License

Apache License 2.0 License