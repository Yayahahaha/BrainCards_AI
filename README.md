# 🧠 BrainCards AI — Smart SRS & Export Studio

**BrainCards AI** is a desktop flashcard and active-recall study application built with Python and **Tkinter**, powered by the **Google Gemini API**. It combines an interactive GUI, a Leitner-style **Spaced Repetition System (SRS)**, asynchronous API processing, sound feedback, and **ReportLab PDF** generation into a single lightweight studio.

---

## ✨ Key Features

* **⚡ Vibrant Interactive GUI:** Dark-themed desktop interface built with `tkinter`, featuring hover glow effects, smooth card flipping, and category/SRS status tracking.
* **🤖 Gemini AI Flashcard Generator:** Automatically generates bilingual (English & Arabic) academic flashcards on any topic using Google's Gemini models (`google-genai`), complete with background threading (`threading`) so the UI never freezes, plus an offline fallback mode.
* **📦 Spaced Repetition System (Leitner Boxes 1–5):** Tracks mastery levels per card (`box` 1 to 5). Correct answers in quiz mode promote the card to the next box, while incorrect answers reset it to Box 1 for frequent review.
* **🎯 Active Recall MCQ Quiz Mode:** Dynamically generates multiple-choice questions by pairing a card's definition with randomized distractors from your deck, complete with instant visual and audio validation.
* **📄 Formatted PDF Export:** Uses **ReportLab** (`SimpleDocTemplate`, `Table`, `Paragraph`) to export your entire deck—including terms, definitions, categories, and SRS box levels—into a clean, printable PDF document.
* **💾 Persistent JSON Storage:** Automatically loads and saves all cards and SRS progress to `cards.json` with full UTF-8 support for Arabic and multilingual text.
* **🔊 Interactive Audio Feedback:** Uses `winsound` in daemon threads to provide non-blocking audio cues for card flips, correct answers, and mistakes on Windows.

---

## 🛠️ Tech Stack & Dependencies

* **Language:** Python 3.10+
* **GUI Framework:** `tkinter` (`messagebox`, `simpledialog`, `filedialog`)
* **AI SDK:** `google-genai` (Google Gemini API)
* **PDF Generation:** `reportlab`
* **Concurrency & Utilities:** `threading`, `json`, `os`, `random`, `datetime`, `winsound`

---

## 📂 Project Structure

```text
BrainCards_AI/
│
├── main.py                  # Main application (VibrantQuizletApp class, GUI, SRS, AI & PDF logic)
├── cards.json               # Active persistent storage for flashcards, categories, and SRS box levels
├── flashcards_data.json     # Supplementary sample flashcard dataset
├── requirements.txt         # Python dependencies (google-genai, reportlab)
└── README.md                # Project documentation