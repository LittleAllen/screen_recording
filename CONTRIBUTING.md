# 貢獻指南

感謝您有興趣為 record-ai 專案做出貢獻！

## 開發環境設定

### 1. Clone 專案

```bash
git clone https://github.com/your-repo/record-ai.git
cd record-ai
```

### 2. 建立虛擬環境

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. 安裝依賴

```bash
# 安裝專案與開發依賴
pip install -e ".[dev]"

# 安裝 pre-commit hooks
pip install pre-commit
pre-commit install
pre-commit install --hook-type commit-msg
```

### 4. 設定 Git commit template

```bash
git config commit.template .gitmessage
```

## 程式碼規範

### 語言規範

**重要：所有程式碼註解、docstring、commit message 必須使用繁體中文 (ZH-TW)**

- ✅ `# 驗證輸入參數`
- ✅ `"""從影片提取音訊"""`
- ✅ `feat(cli): 新增 record 命令`
- ❌ `# 验证输入参数`（簡體中文）
- ❌ `# Validate input parameters`（英文）

### Python 程式碼風格

- 遵循 PEP 8 規範
- 使用 ruff 進行程式碼檢查
- 行長度上限：100 字元
- 使用 type hints

```python
def extract_audio(video_path: Path, output_path: Path | None = None) -> Path:
    """
    從影片提取音訊

    Args:
        video_path: 輸入影片路徑
        output_path: 輸出音訊路徑（選填）

    Returns:
        輸出音訊檔案路徑

    Raises:
        FileAccessError: 檔案不存在時
    """
    pass
```

### 目錄結構

```
src/
├── cli/          # CLI 命令與驗證器
├── lib/          # 基礎設施（FFmpeg, Whisper 包裝）
├── models/       # 資料模型
└── services/     # 業務邏輯服務
tests/            # 測試檔案
examples/         # 範例檔案
specs/            # 規格文件
```

## Git 工作流程

### Commit Message 格式

使用 [Conventional Commits](https://www.conventionalcommits.org/) 規範，但以繁體中文撰寫：

```
類型(範圍): 簡短描述

詳細說明（選填）
```

#### 類型

| 類型 | 說明 |
|------|------|
| `feat` | 新功能 |
| `fix` | 修復錯誤 |
| `docs` | 文件更新 |
| `style` | 程式碼格式（不影響功能） |
| `refactor` | 重構（不新增功能或修復錯誤） |
| `test` | 測試相關 |
| `chore` | 建置/工具相關 |

#### 範圍

| 範圍 | 說明 |
|------|------|
| `cli` | 命令列介面 |
| `lib` | 基礎設施層 |
| `models` | 資料模型 |
| `services` | 服務層 |
| `docs` | 文件 |

#### 範例

```bash
feat(cli): 新增 record 命令
fix(lib): 修正 FFmpeg 音訊編碼問題
docs(readme): 更新安裝說明
refactor(services): 重構字幕生成邏輯
```

### 分支命名

- `feature/xxx` - 新功能
- `fix/xxx` - 錯誤修復
- `docs/xxx` - 文件更新

## 測試

### 執行測試

```bash
# 執行所有測試
pytest

# 執行特定測試檔案
pytest tests/test_recording.py

# 顯示詳細輸出
pytest -v

# 產生覆蓋率報告
pytest --cov=src
```

### 撰寫測試

測試檔案放在 `tests/` 目錄，命名為 `test_*.py`：

```python
"""recorder 服務測試"""

import pytest
from src.services.recorder import ScreenRecorder


class TestScreenRecorder:
    """ScreenRecorder 測試類別"""

    def test_start_recording_creates_process(self) -> None:
        """測試開始錄製會建立程序"""
        pass

    def test_stop_recording_returns_recording(self) -> None:
        """測試停止錄製會返回錄製結果"""
        pass
```

## Pull Request 流程

1. Fork 專案並 clone 到本機
2. 建立新分支：`git checkout -b feature/my-feature`
3. 進行修改並確保測試通過
4. Commit 變更（遵循 commit message 格式）
5. Push 到您的 fork：`git push origin feature/my-feature`
6. 建立 Pull Request

### PR 檢查清單

- [ ] 程式碼通過 `ruff check .`
- [ ] 所有測試通過 `pytest`
- [ ] 新功能有對應的測試
- [ ] 註解和 docstring 使用繁體中文
- [ ] Commit message 符合格式規範
- [ ] 更新相關文件（如適用）

## 問題回報

請使用 GitHub Issues 回報問題，並提供：

1. 問題描述
2. 重現步驟
3. 預期行為 vs 實際行為
4. 環境資訊（OS、Python 版本等）
5. 相關日誌或錯誤訊息

## 授權

貢獻的程式碼將採用與專案相同的 MIT 授權。
