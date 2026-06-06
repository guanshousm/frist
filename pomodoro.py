"""
番茄钟 - 桌面番茄钟应用
标准模式: 25分钟工作 + 5分钟短休, 每4轮后15分钟长休
"""

import tkinter as tk
from tkinter import messagebox
import math
import winsound

# ── 常量 ────────────────────────────────────────────
WORK_SEC = 25 * 60
SHORT_BREAK_SEC = 5 * 60
LONG_BREAK_SEC = 15 * 60
ROUNDS_BEFORE_LONG = 4

# ── 颜色 ────────────────────────────────────────────
BG = "#1e1e2e"
FG = "#cdd6f4"
ACCENT = "#f5c2e7"
BTN_BG = "#313244"
BTN_HOVER = "#45475a"
WORK_COLOR = "#f38ba8"
BREAK_COLOR = "#a6e3a1"
RING_BG = "#313244"
RING_WORK = "#f38ba8"
RING_BREAK = "#a6e3a1"


class PomodoroTimer:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("🍅 番茄钟")
        self.window.geometry("400x520")
        self.window.configure(bg=BG)
        self.window.resizable(False, False)

        # 状态
        self.round = 1                    # 当前第几轮 (1-4)
        self.is_work = True               # True=工作中, False=休息中
        self.total_sec = WORK_SEC         # 当前阶段总秒数
        self.remaining = WORK_SEC         # 剩余秒数
        self.running = False
        self._job = None                  # after() 任务ID

        self._build_ui()
        self._update_display()

    # ── UI 构建 ──────────────────────────────────
    def _build_ui(self):
        # 标题
        tk.Label(self.window, text="🍅 番茄钟", font=("Microsoft YaHei UI", 22, "bold"),
                 bg=BG, fg=ACCENT).pack(pady=(25, 10))

        # 进度环画布
        self.canvas = tk.Canvas(self.window, width=230, height=230,
                                bg=BG, highlightthickness=0)
        self.canvas.pack()

        # 计时数字（画在环中间）
        self.timer_text = self.canvas.create_text(
            115, 115, text="25:00",
            font=("Consolas", 46, "bold"), fill=FG
        )

        # 阶段标签
        self.phase_label = tk.Label(self.window, text="工作中",
                                    font=("Microsoft YaHei UI", 14),
                                    bg=BG, fg=WORK_COLOR)
        self.phase_label.pack(pady=(5, 0))

        # 轮次
        self.round_label = tk.Label(self.window,
                                    text=f"第 {self.round}/{ROUNDS_BEFORE_LONG} 轮",
                                    font=("Microsoft YaHei UI", 11),
                                    bg=BG, fg="#6c7086")
        self.round_label.pack(pady=(2, 15))

        # 按钮栏
        btn_frame = tk.Frame(self.window, bg=BG)
        btn_frame.pack()

        self.start_btn = tk.Button(btn_frame, text="▶  开始",
                                   font=("Microsoft YaHei UI", 11),
                                   bg=BTN_BG, fg=FG, activebackground=BTN_HOVER,
                                   activeforeground=FG, relief="flat",
                                   padx=22, pady=8, command=self._toggle)
        self.start_btn.pack(side="left", padx=5)

        tk.Button(btn_frame, text="↺  重置",
                  font=("Microsoft YaHei UI", 11),
                  bg=BTN_BG, fg=FG, activebackground=BTN_HOVER,
                  activeforeground=FG, relief="flat",
                  padx=22, pady=8, command=self._reset).pack(side="left", padx=5)

        tk.Button(btn_frame, text="⏭  跳过",
                  font=("Microsoft YaHei UI", 11),
                  bg=BTN_BG, fg=FG, activebackground=BTN_HOVER,
                  activeforeground=FG, relief="flat",
                  padx=22, pady=8, command=self._skip).pack(side="left", padx=5)

        # 窗口关闭
        self.window.protocol("WM_DELETE_WINDOW", self._on_close)

    # ── 进度环绘制 ───────────────────────────────
    def _draw_ring(self):
        self.canvas.delete("ring")
        x, y, r = 115, 115, 95
        width = 8

        # 背景环
        self.canvas.create_oval(x - r, y - r, x + r, y + r,
                                outline=RING_BG, width=width, tags="ring")

        if self.total_sec <= 0:
            return

        ratio = self.remaining / self.total_sec
        angle = 360 * ratio
        color = RING_WORK if self.is_work else RING_BREAK

        # 从顶部(90°)顺时针画弧
        start = 90
        extent = -angle  # tkinter 逆时针为正方向

        self.canvas.create_arc(x - r, y - r, x + r, y + r,
                               start=start, extent=extent,
                               outline=color, width=width,
                               style="arc", tags="ring")

    # ── 显示更新 ─────────────────────────────────
    def _update_display(self):
        m, s = divmod(self.remaining, 60)
        self.canvas.itemconfig(self.timer_text, text=f"{m:02d}:{s:02d}")

        if self.is_work:
            self.phase_label.config(text="🔴 工作中", fg=WORK_COLOR)
            self.window.title(f"🍅 {m:02d}:{s:02d} · 工作中")
        else:
            if self._is_long_break():
                self.phase_label.config(text="🟢 长休息", fg=BREAK_COLOR)
                self.window.title(f"☕ {m:02d}:{s:02d} · 长休息")
            else:
                self.phase_label.config(text="🟢 短休息", fg=BREAK_COLOR)
                self.window.title(f"☕ {m:02d}:{s:02d} · 短休息")

        self.round_label.config(text=f"第 {self.round}/{ROUNDS_BEFORE_LONG} 轮")
        self._draw_ring()

    # ── 计时逻辑 ─────────────────────────────────
    def _tick(self):
        if not self.running:
            return
        if self.remaining > 0:
            self.remaining -= 1
            self._update_display()
            self._job = self.window.after(1000, self._tick)
        else:
            self._time_up()

    def _toggle(self):
        if self.running:
            self.running = False
            if self._job:
                self.window.after_cancel(self._job)
                self._job = None
            self.start_btn.config(text="▶  开始")
        else:
            self.running = True
            self.start_btn.config(text="⏸  暂停")
            self._tick()

    def _reset(self):
        self.running = False
        if self._job:
            self.window.after_cancel(self._job)
            self._job = None
        self.start_btn.config(text="▶  开始")
        self.remaining = self.total_sec
        self._update_display()

    def _skip(self):
        """跳过当前阶段"""
        self.running = False
        if self._job:
            self.window.after_cancel(self._job)
            self._job = None
        self.start_btn.config(text="▶  开始")
        self._switch_phase()

    def _time_up(self):
        self.running = False
        if self._job:
            self._job = None
        self.start_btn.config(text="▶  开始")

        # 通知
        self.window.lift()
        self.window.attributes("-topmost", True)
        self.window.after(500, lambda: self.window.attributes("-topmost", False))
        winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
        winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)

        msg = "🎉 工作完成，休息一下！" if self.is_work else "⏰ 休息结束，开始工作！"
        messagebox.showinfo("番茄钟", msg)

        self._switch_phase()

    def _switch_phase(self):
        if self.is_work:
            # 工作结束 → 进入休息
            self.is_work = False
            if self.round >= ROUNDS_BEFORE_LONG:
                self.total_sec = LONG_BREAK_SEC
                self.round = 1
            else:
                self.total_sec = SHORT_BREAK_SEC
        else:
            # 休息结束 → 进入工作
            self.is_work = True
            self.total_sec = WORK_SEC
            if self._is_long_break():
                self.round = 1
            else:
                self.round += 1

        self.remaining = self.total_sec
        self._update_display()

    def _is_long_break(self):
        return self.round >= ROUNDS_BEFORE_LONG

    def _on_close(self):
        self.running = False
        if self._job:
            self.window.after_cancel(self._job)
        self.window.destroy()


# ── 入口 ────────────────────────────────────────────
if __name__ == "__main__":
    app = PomodoroTimer()
    app.window.mainloop()
