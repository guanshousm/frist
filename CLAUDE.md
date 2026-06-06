# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概况

个人工具集目录，位于 `C:\Users\86150\Pictures\frist`。

## 环境

- **操作系统**: Windows 11 Pro
- **Shell**: Bash (Git for Windows)
- **Python**: 3.12 (`/c/Users/86150/AppData/Local/Programs/Python/Python312/python.exe`)
- **Git**: 用户 `guanshousm`，代理 `127.0.0.1:7890`
- **包管理器**: winget
- **主题**: 始终深色

## 项目结构

| 文件 | 说明 |
|---|---|
| `pomodoro.py` | 桌面番茄钟，tkinter GUI |
| `my-first-repo/` | Git 测试仓库，无实际价值 |

## pomodoro.py

标准番茄钟：25分钟工作 → 5分钟短休，每4轮触发15分钟长休。

**启动**:
```bash
python "C:\Users\86150\Pictures\frist\pomodoro.py"
```

**架构**: 单文件，`PomodoroTimer` 类管理全部状态和 UI。核心方法：

| 方法 | 职责 |
|---|---|
| `_build_ui()` | 构建 tkinter 界面（标题、Canvas进度环、按钮） |
| `_tick()` | 每秒倒计时，通过 `window.after(1000, ...)` 循环 |
| `_draw_ring()` | Canvas 画圆弧进度条，颜色随工作/休息切换 |
| `_switch_phase()` | 状态机核心：工作→短休→工作→...→长休→循环 |
| `_time_up()` | 计时结束：系统提示音 + 弹窗 + 自动切换阶段 |

**关键状态变量**: `round`(1-4), `is_work`, `total_sec`, `remaining`, `running`, `_job`

**依赖**: 仅 Python 标准库 (tkinter, winsound, math)，零额外安装。
