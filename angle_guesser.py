import tkinter as tk
from tkinter import ttk, messagebox
import math
import random

class AngleGuesserApp:
    def __init__(self, root):
        self.root = root
        self.root.title("각도 어림 훈련소 (Angle Guesser)")
        self.root.geometry("780x680")
        self.root.minsize(650, 600)
        self.root.configure(bg="#0f172a")

        # 상태 변수
        self.target_angle = 0
        self.base_angle_rad = 0
        self.is_answered = False
        self.round_num = 1
        self.history = []
        self.streak = 0

        # UI 스타일 설정
        self.setup_ui()
        self.new_question()

    def setup_ui(self):
        # 상단 헤더
        header_frame = tk.Frame(self.root, bg="#0f172a")
        header_frame.pack(fill=tk.X, padx=20, pady=(15, 10))

        title_label = tk.Label(
            header_frame,
            text="🎯 각도 어림 훈련소",
            font=("맑은 고딕", 20, "bold"),
            fg="#818cf8",
            bg="#0f172a"
        )
        title_label.pack(anchor="center")

        sub_label = tk.Label(
            header_frame,
            text="화면에 나타난 각도를 보고 숫자를 입력하여 오차를 확인해보세요!",
            font=("맑은 고딕", 10),
            fg="#94a3b8",
            bg="#0f172a"
        )
        sub_label.pack(anchor="center", pady=(2, 0))

        # 옵션 바
        toolbar = tk.Frame(self.root, bg="#1e293b", bd=1, relief=tk.SOLID)
        toolbar.pack(fill=tk.X, padx=20, pady=5)

        tk.Label(toolbar, text="모드:", font=("맑은 고딕", 9, "bold"), fg="#cbd5e1", bg="#1e293b").pack(side=tk.LEFT, padx=(15, 5), pady=8)
        self.mode_var = tk.StringVar(value="기본 (10°~170°)")
        mode_cb = ttk.Combobox(
            toolbar,
            textvariable=self.mode_var,
            values=["기본 (10°~170°)", "360° 전체 (10°~350°)", "예각 집중 (5°~85°)", "둔각 집중 (95°~175°)"],
            state="readonly",
            width=18
        )
        mode_cb.pack(side=tk.LEFT, padx=5, pady=8)
        mode_cb.bind("<<ComboboxSelected>>", lambda e: self.new_question())

        self.rotate_var = tk.BooleanVar(value=True)
        rotate_check = tk.Checkbutton(
            toolbar,
            text="기준선 랜덤 회전 (난이도 UP)",
            variable=self.rotate_var,
            font=("맑은 고딕", 9),
            fg="#e2e8f0",
            bg="#1e293b",
            selectcolor="#0f172a",
            activebackground="#1e293b",
            activeforeground="#e2e8f0",
            command=self.new_question
        )
        rotate_check.pack(side=tk.LEFT, padx=20, pady=8)

        # 메인 영역 (캔버스 + 컨트롤)
        main_frame = tk.Frame(self.root, bg="#0f172a")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # 왼쪽: 캔버스
        canvas_container = tk.Frame(main_frame, bg="#1e293b", bd=1, relief=tk.SOLID)
        canvas_container.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        self.round_label = tk.Label(canvas_container, text="문제 #1", font=("맑은 고딕", 9, "bold"), fg="#38bdf8", bg="#1e293b")
        self.round_label.pack(anchor="nw", padx=12, pady=8)

        self.canvas = tk.Canvas(canvas_container, bg="#0b1120", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        self.canvas.bind("<Configure>", lambda e: self.draw_canvas())

        # 오른쪽: 입력 및 결과 패널
        right_panel = tk.Frame(main_frame, bg="#1e293b", width=280, bd=1, relief=tk.SOLID)
        right_panel.pack(side=tk.RIGHT, fill=tk.Y)
        right_panel.pack_propagate(False)

        # 입력 영역
        self.input_frame = tk.Frame(right_panel, bg="#1e293b")
        self.input_frame.pack(fill=tk.X, padx=15, pady=15)

        tk.Label(
            self.input_frame,
            text="각도는 몇 도(°)일까요?",
            font=("맑은 고딕", 11, "bold"),
            fg="#f8fafc",
            bg="#1e293b"
        ).pack(anchor="w", pady=(0, 8))

        entry_row = tk.Frame(self.input_frame, bg="#1e293b")
        entry_row.pack(fill=tk.X)

        self.entry_var = tk.StringVar()
        self.entry = tk.Entry(
            entry_row,
            textvariable=self.entry_var,
            font=("Consolas", 18, "bold"),
            bg="#0f172a",
            fg="#ffffff",
            insertbackground="#ffffff",
            bd=2,
            relief=tk.FLAT,
            width=6,
            justify="center"
        )
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.entry.bind("<Return>", lambda e: self.submit_guess())

        tk.Label(entry_row, text="°", font=("맑은 고딕", 16, "bold"), fg="#94a3b8", bg="#1e293b").pack(side=tk.LEFT, padx=(6, 10))

        self.submit_btn = tk.Button(
            entry_row,
            text="제출",
            font=("맑은 고딕", 10, "bold"),
            bg="#6366f1",
            fg="white",
            activebackground="#4f46e5",
            activeforeground="white",
            relief=tk.FLAT,
            padx=12,
            pady=4,
            cursor="hand2",
            command=self.submit_guess
        )
        self.submit_btn.pack(side=tk.RIGHT)

        # 결과 영역
        self.result_frame = tk.Frame(right_panel, bg="#0f172a", bd=1, relief=tk.SOLID)
        self.result_frame.pack(fill=tk.X, padx=15, pady=5)

        self.grade_label = tk.Label(
            self.result_frame,
            text="",
            font=("맑은 고딕", 11, "bold"),
            bg="#0f172a",
            fg="#34d399",
            pady=6
        )
        self.grade_label.pack(fill=tk.X)

        detail_box = tk.Frame(self.result_frame, bg="#0f172a")
        detail_box.pack(fill=tk.X, padx=10, pady=(0, 10))

        self.actual_lbl = tk.Label(detail_box, text="실제: -", font=("맑은 고딕", 10), fg="#10b981", bg="#0f172a")
        self.actual_lbl.grid(row=0, column=0, sticky="w", pady=2)

        self.guess_lbl = tk.Label(detail_box, text="예측: -", font=("맑은 고딕", 10), fg="#f59e0b", bg="#0f172a")
        self.guess_lbl.grid(row=1, column=0, sticky="w", pady=2)

        self.diff_lbl = tk.Label(detail_box, text="오차: -", font=("맑은 고딕", 11, "bold"), fg="#ef4444", bg="#0f172a")
        self.diff_lbl.grid(row=2, column=0, sticky="w", pady=2)

        self.next_btn = tk.Button(
            self.result_frame,
            text="다음 문제 ➔ (Enter)",
            font=("맑은 고딕", 10, "bold"),
            bg="#10b981",
            fg="white",
            activebackground="#059669",
            activeforeground="white",
            relief=tk.FLAT,
            pady=6,
            cursor="hand2",
            command=self.new_question
        )
        self.next_btn.pack(fill=tk.X, padx=10, pady=(0, 10))

        # 통계 요약
        stats_frame = tk.Frame(right_panel, bg="#1e293b")
        stats_frame.pack(fill=tk.X, padx=15, pady=15)

        self.stats_lbl = tk.Label(
            stats_frame,
            text="시도: 0회 | 평균 오차: 0.0°\n연속 정답(≤5°): 0회",
            font=("맑은 고딕", 9),
            fg="#94a3b8",
            bg="#1e293b",
            justify="center"
        )
        self.stats_lbl.pack(fill=tk.X)

        self.root.bind("<space>", self.on_space_key)

    def on_space_key(self, event):
        if self.is_answered:
            self.new_question()

    def new_question(self):
        self.is_answered = False
        mode = self.mode_var.get()
        if "예각" in mode:
            self.target_angle = random.randint(5, 85)
        elif "둔각" in mode:
            self.target_angle = random.randint(95, 175)
        elif "360" in mode:
            self.target_angle = random.randint(10, 350)
        else:
            self.target_angle = random.randint(10, 170)

        if self.rotate_var.get():
            self.base_angle_rad = random.uniform(0, 2 * math.pi)
        else:
            self.base_angle_rad = 0.0

        self.round_label.config(text=f"문제 #{self.round_num}")
        self.entry_var.set("")
        self.entry.config(state="normal")
        self.submit_btn.config(state="normal")
        self.next_btn.config(state="disabled")
        self.grade_label.config(text="각도를 맞혀보세요!", fg="#94a3b8")
        self.actual_lbl.config(text="실제: ?")
        self.guess_lbl.config(text="예측: ?")
        self.diff_lbl.config(text="오차: ?")

        self.draw_canvas()
        self.entry.focus_set()

    def draw_canvas(self, guess_angle=None):
        self.canvas.delete("all")
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        if w < 10 or h < 10:
            return

        cx = w / 2
        cy = h / 2
        radius = min(w, h) * 0.38
        arc_r = radius * 0.35

        # 가이드 원 (점선)
        self.canvas.create_oval(
            cx - radius, cy - radius, cx + radius, cy + radius,
            outline="#334155", dash=(3, 3), width=1
        )

        target_rad = math.radians(self.target_angle)
        start_rad = self.base_angle_rad
        end_rad = self.base_angle_rad - target_rad

        # 제출 후 정답 및 예측 시각화
        if self.is_answered and guess_angle is not None:
            guess_rad = math.radians(guess_angle)
            guess_end_rad = self.base_angle_rad - guess_rad

            # 예측 선 (주황 점선)
            gx = cx + radius * math.cos(guess_end_rad)
            gy = cy + radius * math.sin(guess_end_rad)
            self.canvas.create_line(cx, cy, gx, gy, fill="#f59e0b", width=3, dash=(6, 4))
            self.canvas.create_text(
                cx + (radius * 0.7) * math.cos(guess_end_rad),
                cy + (radius * 0.7) * math.sin(guess_end_rad),
                text=f"{guess_angle}°",
                fill="#fbbf24",
                font=("맑은 고딕", 10, "bold")
            )

        # 기준선 1 (Ray 1)
        r1x = cx + radius * math.cos(start_rad)
        r1y = cy + radius * math.sin(start_rad)
        self.canvas.create_line(cx, cy, r1x, r1y, fill="#e2e8f0", width=4, capstyle=tk.ROUND)

        # 각도 선 2 (Ray 2)
        r2x = cx + radius * math.cos(end_rad)
        r2y = cy + radius * math.sin(end_rad)
        line2_color = "#10b981" if self.is_answered else "#60a5fa"
        self.canvas.create_line(cx, cy, r2x, r2y, fill=line2_color, width=4, capstyle=tk.ROUND)

        # 호 (Arc) 그리기
        start_deg = -math.degrees(start_rad)
        extent_deg = self.target_angle
        self.canvas.create_arc(
            cx - arc_r, cy - arc_r, cx + arc_r, cy + arc_r,
            start=start_deg, extent=extent_deg,
            outline="#818cf8", width=3, style=tk.ARC
        )

        if self.is_answered:
            # 실제 각도 텍스트
            mid_rad = (start_rad + end_rad) / 2
            tx = cx + (arc_r * 1.5) * math.cos(mid_rad)
            ty = cy + (arc_r * 1.5) * math.sin(mid_rad)
            self.canvas.create_text(
                tx, ty,
                text=f"{self.target_angle}° (실제)",
                fill="#34d399",
                font=("맑은 고딕", 11, "bold")
            )

        # 중심 꼭짓점 원
        self.canvas.create_oval(cx - 6, cy - 6, cx + 6, cy + 6, fill="#6366f1", outline="#ffffff", width=2)

    def submit_guess(self):
        if self.is_answered:
            self.new_question()
            return

        val = self.entry_var.get().strip()
        if not val:
            return

        try:
            guess = float(val)
            if guess < 0 or guess > 360:
                raise ValueError
        except ValueError:
            messagebox.showwarning("입력 오류", "0도에서 360도 사이의 숫자를 입력해주세요.")
            return

        self.is_answered = True
        diff = abs(self.target_angle - guess)
        signed_diff = guess - self.target_angle

        # 통계 처리
        if diff <= 5:
            self.streak += 1
        else:
            self.streak = 0

        self.history.append(diff)
        avg_diff = sum(self.history) / len(self.history)

        # 결과 UI 업데이트
        self.actual_lbl.config(text=f"실제 각도: {self.target_angle}°")
        self.guess_lbl.config(text=f"내 예측:   {guess:g}°")

        if diff == 0:
            diff_text = "오차: 0° (완벽한 일치! 🎯)"
            grade_text = "🎯 퍼펙트! 신의 눈"
            grade_color = "#34d399"
        elif diff <= 3:
            diff_text = f"오차: {diff:g}° ({'+' if signed_diff > 0 else '-'}{abs(signed_diff):g}°)"
            grade_text = f"⭐ 완벽에 가까워요! (오차 {diff:g}°)"
            grade_color = "#34d399"
        elif diff <= 8:
            diff_text = f"오차: {diff:g}° ({'+' if signed_diff > 0 else '-'}{abs(signed_diff):g}°)"
            grade_text = f"👏 훌륭해요! (오차 {diff:g}°)"
            grade_color = "#38bdf8"
        elif diff <= 15:
            diff_text = f"오차: {diff:g}° ({'+' if signed_diff > 0 else '-'}{abs(signed_diff):g}°)"
            grade_text = f"👍 좋은 어림이에요! (오차 {diff:g}°)"
            grade_color = "#fbbf24"
        else:
            diff_text = f"오차: {diff:g}° ({'+' if signed_diff > 0 else '-'}{abs(signed_diff):g}°)"
            grade_text = f"💡 조금 더 연습해봐요! (오차 {diff:g}°)"
            grade_color = "#f87171"

        self.diff_lbl.config(text=diff_text)
        self.grade_label.config(text=grade_text, fg=grade_color)
        self.stats_lbl.config(
            text=f"시도: {len(self.history)}회 | 평균 오차: {avg_diff:.1f}°\n연속 정답(≤5°): {self.streak}회"
        )

        self.submit_btn.config(state="disabled")
        self.next_btn.config(state="normal")
        self.next_btn.focus_set()

        self.draw_canvas(guess)
        self.round_num += 1

if __name__ == "__main__":
    root = tk.Tk()
    app = AngleGuesserApp(root)
    root.mainloop()
