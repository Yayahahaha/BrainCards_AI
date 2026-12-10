import json
import os
import random
import threading
import tkinter as tk
from tkinter import messagebox, simpledialog, filedialog
from datetime import datetime, timedelta

# مكتبة تصدير PDF
PDF_AVAILABLE = False
try:
    from reportlab.lib.pagesizes import letter
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib import colors
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

# مؤثرات صوتية لنظام ويندوز
try:
    import winsound
    SOUND_AVAILABLE = True
except ImportError:
    SOUND_AVAILABLE = False

# 🔑 ضع مفتاح API الخاص بك من Google AI Studio هنا
GEMINI_API_KEY = "YOUR_GEMINI_ABI_KEY"

GENAI_AVAILABLE = False
try:
    from google import genai
    GENAI_AVAILABLE = True
except Exception:
    GENAI_AVAILABLE = False


class VibrantQuizletApp:
    def __init__(self, root):
        self.root = root
        self.root.title("BrainCards AI — Smart SRS & Export Studio")
        self.root.geometry("720x720")
        self.root.configure(bg="#0b132b")

        self.json_file = "cards.json"
        self.client = None

        if GENAI_AVAILABLE and GEMINI_API_KEY and "YOUR_GEMINI" not in GEMINI_API_KEY:
            try:
                self.client = genai.Client(api_key=GEMINI_API_KEY)
            except Exception as e:
                print(f"API Setup Error: {e}")

        self.cards = self.load_cards()
        self.index = 0
        self.show_front = True

        self.setup_ui()

    def play_sound(self, sound_type):
        if not SOUND_AVAILABLE:
            return

        def _sound():
            try:
                if sound_type == "correct":
                    winsound.Beep(1200, 80)
                elif sound_type == "wrong":
                    winsound.Beep(400, 100)
                elif sound_type == "click":
                    winsound.Beep(800, 30)
            except Exception:
                pass

        threading.Thread(target=_sound, daemon=True).start()

    def load_cards(self):
        default_cards = [
            {"front": "Impermeabile", "back": "Raincoat / معطف مضاد للماء", "cat": "Italian", "box": 1},
            {"front": "Zaino", "back": "Backpack / حقيبة ظهر", "cat": "Italian", "box": 1},
            {"front": "Algorithm", "back": "A step-by-step procedure to solve a problem", "cat": "CS", "box": 1},
            {"front": "Neural Network", "back": "Algorithms mimicking the human brain", "cat": "AI", "box": 1}
        ]
        if os.path.exists(self.json_file):
            try:
                with open(self.json_file, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                    for c in loaded:
                        if "box" not in c:
                            c["box"] = 1
                    return loaded if loaded else default_cards
            except Exception:
                return default_cards
        return default_cards

    def save_cards(self):
        try:
            with open(self.json_file, "w", encoding="utf-8") as f:
                json.dump(self.cards, f, ensure_ascii=False, indent=4)
        except Exception as e:
            print(f"JSON Save Error: {e}")

    def setup_ui(self):
        # Header Banner
        header = tk.Frame(self.root, bg="#1c2541", pady=18)
        header.pack(fill=tk.X)

        tk.Label(
            header, text="✨ BrainCards AI Studio",
            font=("Segoe UI", 22, "bold"), fg="#38bdf8", bg="#1c2541"
        ).pack()

        tk.Label(
            header, text="Spaced Repetition (SRS) • PDF Export • Active Recall",
            font=("Segoe UI", 9, "bold"), fg="#64748b", bg="#1c2541"
        ).pack(pady=2)

        # Status & SRS Box Display
        self.status_label = tk.Label(
            self.root, text="", font=("Segoe UI", 10, "bold"),
            fg="#94a3b8", bg="#0b132b"
        )
        self.status_label.pack(pady=(12, 4))

        # Vibrant Glow Container
        self.glow_frame = tk.Frame(self.root, bg="#0284c7", padx=3, pady=3)
        self.glow_frame.pack(pady=10, padx=35, fill=tk.BOTH, expand=True)

        self.card_frame = tk.Frame(self.glow_frame, bg="#1c2541", cursor="hand2")
        self.card_frame.pack(fill=tk.BOTH, expand=True)
        self.card_frame.bind("<Button-1>", lambda e: self.flip())

        self.card_label = tk.Label(
            self.card_frame, text="", font=("Segoe UI", 16, "bold"),
            bg="#1c2541", fg="#f8fafc", wraplength=480, justify="center"
        )
        self.card_label.pack(expand=True, fill=tk.BOTH, padx=20, pady=20)
        self.card_label.bind("<Button-1>", lambda e: self.flip())

        self.hint_label = tk.Label(
            self.card_frame, text="⚡ Click card to flip term / definition",
            font=("Segoe UI", 9, "italic"), fg="#38bdf8", bg="#1c2541"
        )
        self.hint_label.pack(side=tk.BOTTOM, pady=12)

        # Hover Effect
        self.card_frame.bind("<Enter>", lambda e: self.glow_frame.config(bg="#38bdf8"))
        self.card_frame.bind("<Leave>", lambda e: self.glow_frame.config(bg="#0284c7"))

        # Nav Controls
        nav_frame = tk.Frame(self.root, bg="#0b132b")
        nav_frame.pack(pady=6)

        btn_style = {"font": ("Segoe UI", 10, "bold"), "bd": 0, "cursor": "hand2", "width": 10, "pady": 6}

        tk.Button(nav_frame, text="◀ Prev", command=self.prev_card, bg="#3b82f6", fg="white", **btn_style).grid(row=0, column=0, padx=6)
        tk.Button(nav_frame, text="🔄 Flip", command=self.flip, bg="#0ea5e9", fg="white", **btn_style).grid(row=0, column=1, padx=6)
        tk.Button(nav_frame, text="Next ▶", command=self.next_card, bg="#3b82f6", fg="white", **btn_style).grid(row=0, column=2, padx=6)

        # Action Controls Grid
        action_frame = tk.Frame(self.root, bg="#0b132b")
        action_frame.pack(pady=(6, 18))

        act_style = {"font": ("Segoe UI", 9, "bold"), "bd": 0, "cursor": "hand2", "pady": 7, "width": 14}

        tk.Button(action_frame, text="➕ Add Card", command=self.add_card, bg="#10b981", fg="white", **act_style).grid(row=0, column=0, padx=5, pady=4)
        tk.Button(action_frame, text="🎯 MCQ Quiz", command=self.start_mcq_quiz, bg="#a855f7", fg="white", **act_style).grid(row=0, column=1, padx=5, pady=4)
        tk.Button(action_frame, text="🤖 Gemini AI", command=self.ai_generate, bg="#f59e0b", fg="white", **act_style).grid(row=0, column=2, padx=5, pady=4)
        tk.Button(action_frame, text="📄 Export PDF", command=self.export_pdf, bg="#ec4899", fg="white", **act_style).grid(row=0, column=3, padx=5, pady=4)

        self.update_display()

    def update_display(self):
        if not self.cards:
            self.card_label.config(text="No Cards Available!", fg="#ef4444")
            self.status_label.config(text="0 / 0")
            return

        card = self.cards[self.index]
        total = len(self.cards)
        box = card.get("box", 1)
        self.status_label.config(
            text=f"Card {self.index + 1} of {total}  •  Category: {card.get('cat', 'General')}  •  📦 SRS Level: Box {box}"
        )

        if self.show_front:
            self.card_label.config(text=card['front'], fg="#f8fafc")
            self.card_frame.config(bg="#1c2541")
            self.card_label.config(bg="#1c2541")
            self.hint_label.config(text="📌 TERM — Click to reveal definition", bg="#1c2541", fg="#38bdf8")
        else:
            self.card_label.config(text=card['back'], fg="#38bdf8")
            self.card_frame.config(bg="#0b132b")
            self.card_label.config(bg="#0b132b")
            self.hint_label.config(text="💡 DEFINITION / MEANING", bg="#0b132b", fg="#0ea5e9")

    def flip(self):
        if self.cards:
            self.play_sound("click")
            self.show_front = not self.show_front
            self.update_display()

    def next_card(self):
        if self.cards:
            self.play_sound("click")
            self.index = (self.index + 1) % len(self.cards)
            self.show_front = True
            self.update_display()

    def prev_card(self):
        if self.cards:
            self.play_sound("click")
            self.index = (self.index - 1) % len(self.cards)
            self.show_front = True
            self.update_display()

    def add_card(self):
        f = simpledialog.askstring("Add Card", "Enter Term / Word (Front):")
        if f and f.strip():
            b = simpledialog.askstring("Add Card", "Enter Definition / Meaning (Back):")
            if b and b.strip():
                cat = simpledialog.askstring("Add Card", "Category:") or "General"
                self.cards.append({"front": f.strip(), "back": b.strip(), "cat": cat.strip(), "box": 1})
                self.save_cards()
                self.index = len(self.cards) - 1
                self.show_front = True
                self.update_display()

    # 🎯 نظام الاختبار التفاعلي المدعوم بالتكرار المتباعد (SRS Integrated)
    def start_mcq_quiz(self):
        if len(self.cards) < 2:
            messagebox.showwarning("Quiz Mode", "Please add at least 2 cards to start MCQ Quiz!")
            return

        target_card = random.choice(self.cards)
        correct_term = target_card['front']
        definition = target_card['back']

        other_terms = [c['front'] for c in self.cards if c['front'] != correct_term]
        selected_distractors = random.sample(other_terms, min(3, len(other_terms)))
        options = selected_distractors + [correct_term]
        random.shuffle(options)

        quiz_win = tk.Toplevel(self.root)
        quiz_win.title("🎯 Active Recall SRS Quiz")
        quiz_win.geometry("520x460")
        quiz_win.configure(bg="#0f172a")
        quiz_win.grab_set()

        tk.Label(
            quiz_win, text="💡 What is the correct term for this definition?",
            font=("Segoe UI", 11, "bold"), fg="#38bdf8", bg="#0f172a"
        ).pack(pady=(20, 5))

        def_box = tk.Label(
            quiz_win, text=f"\"{definition}\"", font=("Segoe UI", 12, "italic"),
            fg="#f8fafc", bg="#1e293b", wraplength=440, pady=12, padx=15, bd=1, relief="solid"
        )
        def_box.pack(pady=8, padx=20, fill=tk.X)

        result_label = tk.Label(quiz_win, text="", font=("Segoe UI", 10, "bold"), bg="#0f172a")
        result_label.pack(pady=4)

        def check_ans(chosen):
            if chosen == correct_term:
                self.play_sound("correct")
                # ترقية مستوى البطاقة في SRS (Box Level Up)
                target_card["box"] = min(5, target_card.get("box", 1) + 1)
                self.save_cards()
                self.update_display()

                result_label.config(text=f"🎉 Correct! Promoted to SRS Box {target_card['box']}", fg="#10b981")
                messagebox.showinfo("Quiz", f"Excellent! Card upgraded to Box {target_card['box']}!", parent=quiz_win)
                quiz_win.destroy()
                self.start_mcq_quiz()
            else:
                self.play_sound("wrong")
                # إعادة البطاقة إلى الصندوق الأول عند الخطأ
                target_card["box"] = 1
                self.save_cards()
                self.update_display()

                result_label.config(
                    text=f"❌ Incorrect! Card reset to Box 1.\nCorrect Term: '{correct_term}'",
                    fg="#ef4444"
                )

        btn_frame = tk.Frame(quiz_win, bg="#0f172a")
        btn_frame.pack(pady=8, fill=tk.X, padx=30)

        for opt in options:
            btn = tk.Button(
                btn_frame, text=opt, font=("Segoe UI", 11, "bold"),
                bg="#334155", fg="white", activebackground="#0284c7", bd=0, pady=7, cursor="hand2",
                command=lambda choice=opt: check_ans(choice)
            )
            btn.pack(pady=4, fill=tk.X)

    # 📄 تصدير البطاقات إلى PDF
    def export_pdf(self):
        if not PDF_AVAILABLE:
            messagebox.showerror("Error", "ReportLab library not found! Run: pip install reportlab")
            return

        if not self.cards:
            messagebox.showwarning("Warning", "No cards available to export!")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF Files", "*.pdf")],
            title="Export Flashcards as PDF"
        )
        if not file_path:
            return

        try:
            doc = SimpleDocTemplate(file_path, pagesize=letter)
            elements = []
            styles = getSampleStyleSheet()

            title_style = ParagraphStyle(
                'TitleStyle',
                parent=styles['Heading1'],
                fontSize=20,
                textColor=colors.HexColor("#0284c7"),
                spaceAfter=15
            )

            elements.append(Paragraph("BrainCards AI — Flashcard Collection", title_style))
            elements.append(Spacer(1, 10))

            table_data = [["#", "Term / Front", "Definition / Back", "Category", "SRS Box"]]
            for idx, c in enumerate(self.cards, start=1):
                table_data.append([
                    str(idx),
                    Paragraph(c['front'], styles['Normal']),
                    Paragraph(c['back'], styles['Normal']),
                    c.get('cat', 'General'),
                    f"Box {c.get('box', 1)}"
                ])

            t = Table(table_data, colWidths=[30, 150, 220, 80, 60])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1c2541")),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
                ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor("#f8fafc")),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]))

            elements.append(t)
            doc.build(elements)
            messagebox.showinfo("Success", f"🎉 Flashcards exported successfully to:\n{file_path}")
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export PDF: {str(e)}")

    def ai_generate(self):
        topic = simpledialog.askstring("Gemini AI", "Enter any topic (e.g., Italian, Physics, AI):")
        if not topic or not topic.strip():
            return

        if not self.client:
            messagebox.showinfo("Notice", "Fallback Mode: Add API Key for live AI generation.")
            self.cards.append({"front": topic.capitalize(), "back": f"Essential definition for {topic}", "cat": topic.capitalize(), "box": 1})
            self.save_cards()
            self.index = len(self.cards) - 1
            self.show_front = True
            self.update_display()
            return

        self.status_label.config(text="⏳ Generating flashcard via Gemini AI...")
        threading.Thread(target=self._fetch_ai, args=(topic.strip(),), daemon=True).start()

    def _fetch_ai(self, topic):
        candidate_models = ["gemini-3.7-flash", "gemini-3.6-flash"]
        response = None
        last_error = None

        prompt = f"Provide 1 academic flashcard for '{topic}'. Output structure: Term | Definition (Arabic & English)"

        for model_name in candidate_models:
            try:
                response = self.client.models.generate_content(model=model_name, contents=prompt)
                if response:
                    break
            except Exception as e:
                last_error = e
                continue

        if response and response.text:
            text = response.text.strip()
            if "|" in text:
                term, defn = text.split("|", 1)
            else:
                term, defn = topic.capitalize(), text

            self.root.after(0, self._add_ai_card, term.strip(), defn.strip(), topic.capitalize())
        else:
            self.root.after(0, lambda: messagebox.showerror("AI Error", f"Error: {str(last_error)}"))
            self.root.after(0, self.update_display)

    def _add_ai_card(self, term, defn, cat):
        self.cards.append({"front": term, "back": defn, "cat": cat, "box": 1})
        self.save_cards()
        self.index = len(self.cards) - 1
        self.show_front = True
        self.update_display()
        messagebox.showinfo("Success", f"🎉 Card generated for '{cat}'!")


if __name__ == "__main__":
    root = tk.Tk()
    app = VibrantQuizletApp(root)
    root.mainloop()
