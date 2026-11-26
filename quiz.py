import tkinter as tk
from tkinter import messagebox, simpledialog
import random
import json
import os
import hashlib
from datetime import datetime

# ---------------- STORAGE ----------------
DATA_FILE = "quiz_data.json"

def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r") as f:
                return json.load(f)
        except Exception:
            pass
    return {"users": {}, "scores": []}

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

# ---------------- QUIZ CONTENT ----------------
STAGES = {
    "Science": {
        "emoji": "🔬",
        "color": "#89b4fa",
        "questions": [
            {"q": "Which planet is known as the Red Planet?", "o": ["Venus", "Mars", "Jupiter", "Saturn"], "a": "Mars", "e": "🪐"},
            {"q": "What is the chemical symbol for gold?", "o": ["Go", "Gd", "Au", "Ag"], "a": "Au", "e": "🥇"},
            {"q": "Which element has the symbol 'O'?", "o": ["Osmium", "Oxygen", "Gold", "Oganesson"], "a": "Oxygen", "e": "⚗️"},
            {"q": "What is the speed of light (approx)?", "o": ["300,000 km/s", "150,000 km/s", "1,000 km/s", "3,000 km/s"], "a": "300,000 km/s", "e": "💡"},
            {"q": "What gas do plants absorb from the air?", "o": ["Oxygen", "Nitrogen", "Carbon Dioxide", "Hydrogen"], "a": "Carbon Dioxide", "e": "🌿"},
        ],
    },
    "Geography": {
        "emoji": "🌍",
        "color": "#a6e3a1",
        "questions": [
            {"q": "How many continents are there on Earth?", "o": ["5", "6", "7", "8"], "a": "7", "e": "🌍"},
            {"q": "What is the largest ocean?", "o": ["Atlantic", "Indian", "Arctic", "Pacific"], "a": "Pacific", "e": "🌊"},
            {"q": "Which country has the most people?", "o": ["USA", "India", "China", "Indonesia"], "a": "India", "e": "👥"},
            {"q": "What is the capital of Japan?", "o": ["Seoul", "Beijing", "Tokyo", "Bangkok"], "a": "Tokyo", "e": "🗼"},
            {"q": "Which is the longest river?", "o": ["Amazon", "Nile", "Yangtze", "Mississippi"], "a": "Nile", "e": "🏞️"},
        ],
    },
    "History": {
        "emoji": "🏛️",
        "color": "#f9e2af",
        "questions": [
            {"q": "In which year did World War II end?", "o": ["1943", "1944", "1945", "1946"], "a": "1945", "e": "⚔️"},
            {"q": "Who was the first President of the USA?", "o": ["Lincoln", "Washington", "Jefferson", "Adams"], "a": "Washington", "e": "🎩"},
            {"q": "Which ancient wonder was in Egypt?", "o": ["Hanging Gardens", "Colossus", "Great Pyramid", "Lighthouse"], "a": "Great Pyramid", "e": "🔺"},
            {"q": "The Renaissance began in which country?", "o": ["France", "Italy", "Spain", "Germany"], "a": "Italy", "e": "🎨"},
            {"q": "Who painted the Mona Lisa?", "o": ["Van Gogh", "Picasso", "Da Vinci", "Michelangelo"], "a": "Da Vinci", "e": "🖼️"},
        ],
    },
    "Tech": {
        "emoji": "💻",
        "color": "#cba6f7",
        "questions": [
            {"q": "Which language is primarily used for data science?", "o": ["Java", "Python", "C++", "PHP"], "a": "Python", "e": "🐍"},
            {"q": "What does 'CPU' stand for?", "o": ["Central Process Unit", "Central Processing Unit", "Computer Personal Unit", "Control Processing Unit"], "a": "Central Processing Unit", "e": "🧠"},
            {"q": "What does 'HTML' stand for?", "o": ["HyperText Markup Language", "HighText Machine Language", "HyperTool Multi Language", "Hyperlink Text Mark Language"], "a": "HyperText Markup Language", "e": "🌐"},
            {"q": "Who created Linux?", "o": ["Bill Gates", "Linus Torvalds", "Steve Jobs", "Mark Zuckerberg"], "a": "Linus Torvalds", "e": "🐧"},
            {"q": "Binary 1010 equals which decimal?", "o": ["8", "10", "12", "14"], "a": "10", "e": "🔢"},
        ],
    },
    "Animals": {
        "emoji": "🦁",
        "color": "#fab387",
        "questions": [
            {"q": "What is the largest mammal?", "o": ["Elephant", "Blue Whale", "Giraffe", "Polar Bear"], "a": "Blue Whale", "e": "🐋"},
            {"q": "What is the fastest land animal?", "o": ["Lion", "Cheetah", "Horse", "Leopard"], "a": "Cheetah", "e": "🐆"},
            {"q": "Which bird cannot fly?", "o": ["Eagle", "Penguin", "Parrot", "Sparrow"], "a": "Penguin", "e": "🐧"},
            {"q": "How many legs does a spider have?", "o": ["6", "8", "10", "12"], "a": "8", "e": "🕷️"},
            {"q": "Which animal is known as 'king of the jungle'?", "o": ["Tiger", "Elephant", "Lion", "Bear"], "a": "Lion", "e": "🦁"},
        ],
    },
}

DIFFICULTIES = {
    "Easy":   {"time": 20, "multiplier": 1},
    "Medium": {"time": 15, "multiplier": 2},
    "Hard":   {"time": 10, "multiplier": 3},
}

# ---------------- APP ----------------
class QuizApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🧠 Visual Quiz — Accounts & Leaderboard")
        self.root.geometry("800x640")
        self.root.configure(bg="#1e1e2e")
        self.root.resizable(False, False)

        self.data = load_data()
        self.current_user = None

        # Game state
        self.questions = []
        self.current_index = 0
        self.score = 0
        self.correct_count = 0
        self.time_left = 0
        self.timer_job = None
        self.answered = False
        self.stage_name = None
        self.difficulty = None

        self.show_login_screen()

    # ---------- UTILITIES ----------
    def clear_screen(self):
        for w in self.root.winfo_children():
            w.destroy()
        if self.timer_job:
            try:
                self.root.after_cancel(self.timer_job)
            except Exception:
                pass
            self.timer_job = None

    def header(self, title, subtitle=None, back=None):
        top = tk.Frame(self.root, bg="#181825")
        top.pack(fill="x")
        inner = tk.Frame(top, bg="#181825")
        inner.pack(fill="x", padx=20, pady=12)
        if back:
            tk.Button(inner, text="←", font=("Segoe UI", 16, "bold"),
                      bg="#181825", fg="#cdd6f4", bd=0, cursor="hand2",
                      command=back).pack(side="left", padx=(0, 10))
        tk.Label(inner, text=title, font=("Segoe UI", 18, "bold"),
                 bg="#181825", fg="#cdd6f4").pack(side="left")
        if subtitle:
            tk.Label(inner, text=subtitle, font=("Segoe UI", 11),
                     bg="#181825", fg="#a6adc8").pack(side="left", padx=15)

    # ---------- LOGIN / SIGNUP ----------
    def show_login_screen(self):
        self.clear_screen()
        frame = tk.Frame(self.root, bg="#1e1e2e")
        frame.pack(expand=True)

        tk.Label(frame, text="🧠", font=("Segoe UI Emoji", 70),
                 bg="#1e1e2e", fg="#f5c2e7").pack(pady=(0, 5))
        tk.Label(frame, text="VISUAL QUIZ", font=("Segoe UI", 30, "bold"),
                 bg="#1e1e2e", fg="#cdd6f4").pack()
        tk.Label(frame, text="Login or create an account to play",
                 font=("Segoe UI", 12), bg="#1e1e2e", fg="#a6adc8").pack(pady=(0, 25))

        form = tk.Frame(frame, bg="#1e1e2e")
        form.pack()

        tk.Label(form, text="Username", font=("Segoe UI", 11),
                 bg="#1e1e2e", fg="#a6adc8", anchor="w").grid(row=0, column=0, sticky="w")
        self.username_entry = tk.Entry(form, font=("Segoe UI", 13), width=28,
                                       bg="#313244", fg="#cdd6f4", insertbackground="#cdd6f4",
                                       bd=0)
        self.username_entry.grid(row=1, column=0, pady=(4, 12), ipady=8, padx=(0, 10))

        tk.Label(form, text="Password", font=("Segoe UI", 11),
                 bg="#1e1e2e", fg="#a6adc8", anchor="w").grid(row=2, column=0, sticky="w")
        self.password_entry = tk.Entry(form, font=("Segoe UI", 13), width=28,
                                       bg="#313244", fg="#cdd6f4", insertbackground="#cdd6f4",
                                       bd=0, show="•")
        self.password_entry.grid(row=3, column=0, pady=(4, 20), ipady=8, padx=(0, 10))

        btns = tk.Frame(frame, bg="#1e1e2e")
        btns.pack()
        tk.Button(btns, text="  LOGIN  ", font=("Segoe UI", 13, "bold"),
                  bg="#89b4fa", fg="#1e1e2e", bd=0, padx=15, pady=8, cursor="hand2",
                  command=self.login).pack(side="left", padx=6)
        tk.Button(btns, text="  SIGN UP  ", font=("Segoe UI", 13, "bold"),
                  bg="#a6e3a1", fg="#1e1e2e", bd=0, padx=15, pady=8, cursor="hand2",
                  command=self.signup).pack(side="left", padx=6)
        tk.Button(btns, text="  GUEST  ", font=("Segoe UI", 13, "bold"),
                  bg="#45475a", fg="#cdd6f4", bd=0, padx=15, pady=8, cursor="hand2",
                  command=self.play_as_guest).pack(side="left", padx=6)

    def login(self):
        u = self.username_entry.get().strip()
        p = self.password_entry.get()
        if not u or not p:
            messagebox.showwarning("Missing info", "Enter both username and password.")
            return
        users = self.data["users"]
        if u not in users:
            messagebox.showerror("Login failed", "User not found. Try signing up.")
            return
        if users[u]["password"] != hash_password(p):
            messagebox.showerror("Login failed", "Incorrect password.")
            return
        self.current_user = u
        self.show_home()

    def signup(self):
        u = self.username_entry.get().strip()
        p = self.password_entry.get()
        if not u or not p:
            messagebox.showwarning("Missing info", "Enter both username and password.")
            return
        if len(u) < 3:
            messagebox.showwarning("Invalid username", "Username must be at least 3 characters.")
            return
        if len(p) < 4:
            messagebox.showwarning("Weak password", "Password must be at least 4 characters.")
            return
        if u in self.data["users"]:
            messagebox.showerror("Sign up failed", "Username already taken.")
            return
        self.data["users"][u] = {
            "password": hash_password(p),
            "created": datetime.now().isoformat(timespec="seconds"),
            "total_score": 0,
            "games": 0,
            "best": {},
        }
        save_data(self.data)
        messagebox.showinfo("Welcome!", f"Account created for '{u}'. You're logged in.")
        self.current_user = u
        self.show_home()

    def play_as_guest(self):
        self.current_user = "Guest"
        self.show_home()

    # ---------- HOME ----------
    def show_home(self):
        self.clear_screen()
        self.header(f"Hi, {self.current_user} 👋")

        if self.current_user != "Guest":
            info = self.data["users"][self.current_user]
            stats = f"Games: {info['games']}   •   Total points: {info['total_score']}"
        else:
            stats = "Guest mode — scores not saved"
        tk.Label(self.root, text=stats, font=("Segoe UI", 11),
                 bg="#1e1e2e", fg="#a6adc8").pack(pady=(15, 20))

        tk.Label(self.root, text="CHOOSE A STAGE", font=("Segoe UI", 13, "bold"),
                 bg="#1e1e2e", fg="#cdd6f4").pack(pady=(10, 15))

        grid = tk.Frame(self.root, bg="#1e1e2e")
        grid.pack()

        for i, (name, info) in enumerate(STAGES.items()):
            card = tk.Frame(grid, bg="#313244", cursor="hand2")
            card.grid(row=i // 3, column=i % 3, padx=10, pady=10, ipadx=10, ipady=15)
            emoji = tk.Label(card, text=info["emoji"], font=("Segoe UI Emoji", 34),
                             bg="#313244")
            emoji.pack()
            lbl = tk.Label(card, text=name, font=("Segoe UI", 13, "bold"),
                           bg="#313244", fg=info["color"])
            lbl.pack(pady=(5, 0))
            best = ""
            if self.current_user != "Guest":
                b = self.data["users"][self.current_user]["best"].get(name)
                if b:
                    best = f"Best: {b}"
            tk.Label(card, text=best, font=("Segoe UI", 9),
                     bg="#313244", fg="#a6adc8").pack()

            for w in (card, emoji, lbl):
                w.bind("<Button-1>", lambda e, n=name: self.choose_difficulty(n))

        bottom = tk.Frame(self.root, bg="#1e1e2e")
        bottom.pack(pady=30)
        tk.Button(bottom, text="🏆 LEADERBOARD", font=("Segoe UI", 12, "bold"),
                  bg="#f9e2af", fg="#1e1e2e", bd=0, padx=15, pady=8, cursor="hand2",
                  command=self.show_leaderboard).pack(side="left", padx=6)
        tk.Button(bottom, text="LOGOUT", font=("Segoe UI", 12, "bold"),
                  bg="#45475a", fg="#cdd6f4", bd=0, padx=15, pady=8, cursor="hand2",
                  command=self.logout).pack(side="left", padx=6)

    def logout(self):
        self.current_user = None
        self.show_login_screen()

    # ---------- DIFFICULTY ----------
    def choose_difficulty(self, stage):
        self.stage_name = stage
        self.clear_screen()
        self.header(f"{STAGES[stage]['emoji']}  {stage}", back=self.show_home)

        tk.Label(self.root, text="SELECT DIFFICULTY", font=("Segoe UI", 13, "bold"),
                 bg="#1e1e2e", fg="#cdd6f4").pack(pady=25)

        row = tk.Frame(self.root, bg="#1e1e2e")
        row.pack()

        colors = {"Easy": "#a6e3a1", "Medium": "#f9e2af", "Hard": "#f38ba8"}
        for d, cfg in DIFFICULTIES.items():
            card = tk.Frame(row, bg="#313244", cursor="hand2", padx=20, pady=20)
            card.pack(side="left", padx=12)
            tk.Label(card, text=d, font=("Segoe UI", 16, "bold"),
                     bg="#313244", fg=colors[d]).pack()
            tk.Label(card, text=f"⏱ {cfg['time']}s per question",
                     font=("Segoe UI", 10), bg="#313244", fg="#a6adc8").pack(pady=4)
            tk.Label(card, text=f"⚡ {cfg['multiplier']}x points",
                     font=("Segoe UI", 10), bg="#313244", fg="#a6adc8").pack()
            for w in card.winfo_children() + [card]:
                w.bind("<Button-1>", lambda e, dd=d: self.start_quiz(dd))

    # ---------- QUIZ ----------
    def start_quiz(self, difficulty):
        self.difficulty = difficulty
        pool = STAGES[self.stage_name]["questions"][:]
        random.shuffle(pool)
        self.questions = pool
        self.current_index = 0
        self.score = 0
        self.correct_count = 0
        self.show_question()

    def show_question(self):
        self.clear_screen()
        self.answered = False
        if self.current_index >= len(self.questions):
            self.show_results()
            return

        self.time_left = DIFFICULTIES[self.difficulty]["time"]
        q = self.questions[self.current_index]

        top = tk.Frame(self.root, bg="#1e1e2e")
        top.pack(fill="x", padx=30, pady=15)
        tk.Label(top, text=f"{self.stage_name} • {self.difficulty}",
                 font=("Segoe UI", 11, "bold"), bg="#1e1e2e",
                 fg=STAGES[self.stage_name]["color"]).pack(side="left")
        tk.Label(top, text=f"Q {self.current_index + 1}/{len(self.questions)}",
                 font=("Segoe UI", 11), bg="#1e1e2e", fg="#a6adc8").pack(side="left", padx=15)
        self.score_label = tk.Label(top, text=f"⭐ {self.score}",
                                    font=("Segoe UI", 12, "bold"),
                                    bg="#1e1e2e", fg="#f9e2af")
        self.score_label.pack(side="left", padx=10)
        self.timer_label = tk.Label(top, text=f"⏱ {self.time_left}s",
                                    font=("Segoe UI", 12, "bold"),
                                    bg="#1e1e2e", fg="#a6e3a1")
        self.timer_label.pack(side="right")

        tk.Label(self.root, text=q["e"], font=("Segoe UI Emoji", 60),
                 bg="#1e1e2e").pack(pady=(25, 10))
        tk.Label(self.root, text=q["q"], font=("Segoe UI", 17, "bold"),
                 bg="#1e1e2e", fg="#cdd6f4", wraplength=700).pack(pady=10)

        self.option_buttons = []
        opt_frame = tk.Frame(self.root, bg="#1e1e2e")
        opt_frame.pack(pady=20)
        for i, opt in enumerate(q["o"]):
            btn = tk.Button(opt_frame, text=f"{chr(65+i)}.  {opt}",
                            font=("Segoe UI", 12), width=32, pady=9,
                            bg="#313244", fg="#cdd6f4", activebackground="#45475a",
                            bd=0, cursor="hand2",
                            command=lambda o=opt: self.check_answer(o))
            btn.grid(row=i // 2, column=i % 2, padx=8, pady=6)
            self.option_buttons.append(btn)

        self.start_timer()

    def start_timer(self):
        if self.answered:
            return
        if self.time_left > 0:
            self.timer_label.config(text=f"⏱ {self.time_left}s")
            if self.time_left <= 5:
                self.timer_label.config(fg="#f38ba8")
            self.time_left -= 1
            self.timer_job = self.root.after(1000, self.start_timer)
        else:
            self.check_answer(None)

    def check_answer(self, selected):
        if self.answered:
            return
        self.answered = True
        if self.timer_job:
            try:
                self.root.after_cancel(self.timer_job)
            except Exception:
                pass

        correct = self.questions[self.current_index]["a"]
        for btn in self.option_buttons:
            text = btn.cget("text").split(".  ", 1)[1]
            if text == correct:
                btn.config(bg="#a6e3a1", fg="#1e1e2e")
            elif text == selected:
                btn.config(bg="#f38ba8", fg="#1e1e2e")
            btn.config(state="disabled")

        if selected == correct:
            self.correct_count += 1
            pts = 10 * DIFFICULTIES[self.difficulty]["multiplier"]
            # small time bonus
            if self.time_left > 0:
                pts += self.time_left
            self.score += pts
            self.score_label.config(text=f"⭐ {self.score}")

        self.root.after(1200, self.next_question)

    def next_question(self):
        self.current_index += 1
        self.show_question()

    # ---------- RESULTS ----------
    def show_results(self):
        # Persist score
        if self.current_user != "Guest":
            u = self.data["users"][self.current_user]
            u["games"] += 1
            u["total_score"] += self.score
            key = self.stage_name
            if self.score > u["best"].get(key, 0):
                u["best"][key] = self.score
            self.data["scores"].append({
                "user": self.current_user,
                "stage": self.stage_name,
                "difficulty": self.difficulty,
                "score": self.score,
                "correct": self.correct_count,
                "total": len(self.questions),
                "date": datetime.now().isoformat(timespec="seconds"),
            })
            save_data(self.data)

        self.clear_screen()
        frame = tk.Frame(self.root, bg="#1e1e2e")
        frame.pack(expand=True)

        total = len(self.questions)
        pct = self.correct_count / total if total else 0
        if pct == 1.0:
            emoji, msg, col = "🏆", "PERFECT!", "#f9e2af"
        elif pct >= 0.7:
            emoji, msg, col = "🎉", "GREAT JOB!", "#a6e3a1"
        elif pct >= 0.4:
            emoji, msg, col = "👍", "NOT BAD!", "#89b4fa"
        else:
            emoji, msg, col = "📚", "KEEP PRACTICING!", "#f38ba8"

        tk.Label(frame, text=emoji, font=("Segoe UI Emoji", 80), bg="#1e1e2e").pack(pady=(0, 8))
        tk.Label(frame, text=msg, font=("Segoe UI", 26, "bold"),
                 bg="#1e1e2e", fg=col).pack()
        tk.Label(frame, text=f"{self.stage_name}  •  {self.difficulty}",
                 font=("Segoe UI", 12), bg="#1e1e2e", fg="#a6adc8").pack(pady=(8, 3))
        tk.Label(frame, text=f"Correct: {self.correct_count}/{total}   •   Points: {self.score}",
                 font=("Segoe UI", 14), bg="#1e1e2e", fg="#cdd6f4").pack(pady=5)

        btns = tk.Frame(frame, bg="#1e1e2e")
        btns.pack(pady=25)
        tk.Button(btns, text="  PLAY AGAIN  ", font=("Segoe UI", 12, "bold"),
                  bg="#89b4fa", fg="#1e1e2e", bd=0, padx=15, pady=8,
                  cursor="hand2", command=lambda: self.start_quiz(self.difficulty)).pack(side="left", padx=6)
        tk.Button(btns, text="  OTHER STAGE  ", font=("Segoe UI", 12, "bold"),
                  bg="#a6e3a1", fg="#1e1e2e", bd=0, padx=15, pady=8,
                  cursor="hand2", command=self.show_home).pack(side="left", padx=6)
        tk.Button(btns, text="  LEADERBOARD  ", font=("Segoe UI", 12, "bold"),
                  bg="#f9e2af", fg="#1e1e2e", bd=0, padx=15, pady=8,
                  cursor="hand2", command=self.show_leaderboard).pack(side="left", padx=6)

    # ---------- LEADERBOARD ----------
    def show_leaderboard(self):
        self.clear_screen()
        self.header("🏆 Leaderboard", back=self.show_home)

        notebook = tk.Frame(self.root, bg="#1e1e2e")
        notebook.pack(fill="both", expand=True, padx=20, pady=15)

        # Tabs
        tab_bar = tk.Frame(notebook, bg="#1e1e2e")
        tab_bar.pack(fill="x")
        content = tk.Frame(notebook, bg="#1e1e2e")
        content.pack(fill="both", expand=True, pady=10)

        def render_global():
            for w in content.winfo_children():
                w.destroy()
            scores = sorted(self.data["scores"], key=lambda s: s["score"], reverse=True)[:15]
            if not scores:
                tk.Label(content, text="No scores yet. Play a stage!",
                         font=("Segoe UI", 12), bg="#1e1e2e", fg="#a6adc8").pack(pady=30)
                return
            header_row = tk.Frame(content, bg="#181825")
            header_row.pack(fill="x", pady=(0, 4))
            for text, w in [("#", 5), ("Player", 15), ("Stage", 15), ("Diff", 10), ("Score", 10)]:
                tk.Label(header_row, text=text, font=("Segoe UI", 10, "bold"),
                         bg="#181825", fg="#a6adc8", width=w, anchor="w").pack(side="left", padx=4, ipady=6)
            for i, s in enumerate(scores, 1):
                bg = "#313244" if i % 2 else "#292b3a"
                row = tk.Frame(content, bg=bg)
                row.pack(fill="x")
                medal = {1: "🥇", 2: "🥈", 3: "🥉"}.get(i, str(i))
                for text, w in [(medal, 5), (s["user"], 15), (s["stage"], 15),
                                (s["difficulty"], 10), (str(s["score"]), 10)]:
                    tk.Label(row, text=text, font=("Segoe UI", 11),
                             bg=bg, fg="#cdd6f4", width=w, anchor="w").pack(side="left", padx=4, ipady=6)

        def render_personal():
            for w in content.winfo_children():
                w.destroy()
            if self.current_user == "Guest":
                tk.Label(content, text="Guest mode — no personal stats.",
                         font=("Segoe UI", 12), bg="#1e1e2e", fg="#a6adc8").pack(pady=30)
                return
            u = self.data["users"][self.current_user]
            tk.Label(content, text=f"Games played: {u['games']}",
                     font=("Segoe UI", 13), bg="#1e1e2e", fg="#cdd6f4").pack(anchor="w", pady=4)
            tk.Label(content, text=f"Total points: {u['total_score']}",
                     font=("Segoe UI", 13), bg="#1e1e2e", fg="#cdd6f4").pack(anchor="w", pady=4)
            tk.Label(content, text="Personal bests:",
                     font=("Segoe UI", 12, "bold"), bg="#1e1e2e", fg="#a6adc8").pack(anchor="w", pady=(15, 5))
            if not u["best"]:
                tk.Label(content, text="No personal bests yet.",
                         font=("Segoe UI", 11), bg="#1e1e2e", fg="#a6adc8").pack(anchor="w")
                return
            for stage, pts in sorted(u["best"].items(), key=lambda kv: kv[1], reverse=True):
                r = tk.Frame(content, bg="#313244")
                r.pack(fill="x", pady=2)
                tk.Label(r, text=STAGES.get(stage, {}).get("emoji", "•"),
                         font=("Segoe UI Emoji", 14), bg="#313244").pack(side="left", padx=8)
                tk.Label(r, text=stage, font=("Segoe UI", 12),
                         bg="#313244", fg="#cdd6f4", width=18, anchor="w").pack(side="left")
                tk.Label(r, text=f"{pts} pts", font=("Segoe UI", 12, "bold"),
                         bg="#313244", fg="#f9e2af").pack(side="left", padx=10)

        def select(tab):
            for b in tabs.values():
                b.config(bg="#1e1e2e", fg="#a6adc8")
            tab.config(bg="#313244", fg="#cdd6f4")

        global_btn = tk.Button(tab_bar, text="  GLOBAL  ", font=("Segoe UI", 11, "bold"),
                               bg="#1e1e2e", fg="#a6adc8", bd=0, padx=10, pady=6, cursor="hand2")
        personal_btn = tk.Button(tab_bar, text="  MY STATS  ", font=("Segoe UI", 11, "bold"),
                                 bg="#1e1e2e", fg="#a6adc8", bd=0, padx=10, pady=6, cursor="hand2")
        tabs = {"global": global_btn, "personal": personal_btn}
        global_btn.pack(side="left", padx=(0, 4))
        personal_btn.pack(side="left")

        global_btn.config(command=lambda: (select(global_btn), render_global()))
        personal_btn.config(command=lambda: (select(personal_btn), render_personal()))

        select(global_btn)
        render_global()


if __name__ == "__main__":
    root = tk.Tk()
    app = QuizApp(root)
    root.mainloop()