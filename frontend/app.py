import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from backend.database import initialize_database
from backend import logic
from backend import player_stats

class TennisTrackerApp:
    def __init__(self):
        initialize_database()
        player_stats.initialize_player_stats()
        self.root = tk.Tk()
        self.root.title("Tennis Match Tracker")
        self.root.geometry("980x700")
        self.root.minsize(820, 600)
        self.style = ttk.Style()
        try:
            self.style.theme_use("clam")
        except tk.TclError:
            pass
        self.style.configure("Title.TLabel", font=("Helvetica", 22, "bold"))
        self.style.configure("Sub.TLabel", font=("Helvetica", 10))
        self.build()

    def run(self):
        self.root.mainloop()

    def build(self):
        outer = ttk.Frame(self.root, padding=18)
        outer.pack(fill="both", expand=True)
        ttk.Label(outer, text="Tennis Match Tracker", style="Title.TLabel").pack(anchor="w")
        ttk.Label(outer, text="Log results, follow your progress, and explore future matchups.",
                  style="Sub.TLabel").pack(anchor="w", pady=(2, 14))

        self.tabs = ttk.Notebook(outer)
        self.tabs.pack(fill="both", expand=True)
        self.dashboard = ttk.Frame(self.tabs, padding=12)
        self.entry = ttk.Frame(self.tabs, padding=12)
        self.history = ttk.Frame(self.tabs, padding=12)
        self.prediction = ttk.Frame(self.tabs, padding=12)
        self.tabs.add(self.dashboard, text="Dashboard")
        self.tabs.add(self.entry, text="Add Match")
        self.tabs.add(self.history, text="Match History")
        self.tabs.add(self.prediction, text="Matchup Estimate")
        self.players = ttk.Frame(self.tabs, padding=12)
        self.tabs.add(self.players, text="Player Statistics")
        self.build_dashboard()
        self.build_entry()
        self.build_history()
        self.build_prediction()
        self.build_player_stats()
        self.refresh()

    def build_dashboard(self):
        ttk.Label(self.dashboard, text="Your season at a glance", font=("Helvetica", 16, "bold")).pack(anchor="w", pady=(0, 12))
        self.stat_labels = {}
        grid = ttk.Frame(self.dashboard)
        grid.pack(fill="x")
        for i, (key, label) in enumerate([
            ("total", "Matches"), ("wins", "Wins"), ("losses", "Losses"), ("win_pct", "Win rate")
        ]):
            card = ttk.LabelFrame(grid, text=label, padding=16)
            card.grid(row=0, column=i, sticky="nsew", padx=(0, 8))
            value = ttk.Label(card, text="0", font=("Helvetica", 20, "bold"))
            value.pack()
            self.stat_labels[key] = value
            grid.columnconfigure(i, weight=1)
        self.avg_label = ttk.Label(self.dashboard, text="Average self-rating: —", font=("Helvetica", 11))
        self.avg_label.pack(anchor="w", pady=18)
        ttk.Label(self.dashboard, text="Tip: Add matches consistently so your history and matchup estimates become more useful.",
                  wraplength=760).pack(anchor="w", pady=8)

    def build_entry(self):
        ttk.Label(self.entry, text="Record a match", font=("Helvetica", 16, "bold")).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 12))
        self.fields = {}
        specs = [
            ("Date (YYYY-MM-DD)", date.today().isoformat()),
            ("Opponent", ""),
            ("Result", "Win"),
            ("Score", ""),
            ("Your rating (1-10)", "5"),
            ("Opponent rating (1-10)", "5"),
            ("Notes", "")
        ]
        for r, (label, default) in enumerate(specs, start=1):
            ttk.Label(self.entry, text=label).grid(row=r, column=0, sticky="w", padx=(0, 16), pady=7)
            if label == "Result":
                widget = ttk.Combobox(self.entry, values=["Win", "Loss"], state="readonly", width=34)
                widget.set(default)
            else:
                widget = ttk.Entry(self.entry, width=38)
                widget.insert(0, default)
            widget.grid(row=r, column=1, sticky="w", pady=7)
            self.fields[label] = widget
        ttk.Button(self.entry, text="Save Match", command=self.save_match).grid(row=8, column=1, sticky="w", pady=14)

    def save_match(self):
        try:
            val = lambda k: self.fields[k].get()
            logic.add_match(val("Date (YYYY-MM-DD)"), val("Opponent"), val("Result"),
                            val("Score"), val("Your rating (1-10)"),
                            val("Opponent rating (1-10)"), val("Notes"))
            messagebox.showinfo("Saved", "Your match has been saved.")
            self.fields["Opponent"].delete(0, "end")
            self.fields["Score"].delete(0, "end")
            self.fields["Notes"].delete(0, "end")
            self.refresh()
            self.tabs.select(self.dashboard)
        except Exception as exc:
            messagebox.showerror("Could not save match", str(exc))

    def build_history(self):
        ttk.Label(self.history, text="Past matches", font=("Helvetica", 16, "bold")).pack(anchor="w", pady=(0, 10))
        cols = ("date", "opponent", "result", "score", "self", "opponent_rating")
        self.tree = ttk.Treeview(self.history, columns=cols, show="headings", height=19)
        labels = {"date":"Date", "opponent":"Opponent", "result":"Result", "score":"Score",
                  "self":"Your rating", "opponent_rating":"Opponent rating"}
        widths = {"date":105, "opponent":190, "result":85, "score":130, "self":105, "opponent_rating":125}
        for c in cols:
            self.tree.heading(c, text=labels[c])
            self.tree.column(c, width=widths[c], anchor="center")
        self.tree.pack(fill="both", expand=True)

    def build_prediction(self):
        ttk.Label(self.prediction, text="Estimate a future matchup", font=("Helvetica", 16, "bold")).pack(anchor="w", pady=(0, 12))
        form = ttk.Frame(self.prediction)
        form.pack(anchor="w")
        ttk.Label(form, text="Opponent name").grid(row=0, column=0, sticky="w", padx=(0, 12), pady=8)
        self.pred_name = ttk.Entry(form, width=32)
        self.pred_name.grid(row=0, column=1, pady=8)
        ttk.Label(form, text="Opponent rating (1-10)").grid(row=1, column=0, sticky="w", padx=(0, 12), pady=8)
        self.pred_rating = ttk.Entry(form, width=32)
        self.pred_rating.insert(0, "5")
        self.pred_rating.grid(row=1, column=1, pady=8)
        ttk.Button(form, text="Estimate outcome", command=self.show_prediction).grid(row=2, column=1, sticky="w", pady=12)
        self.pred_result = ttk.Label(self.prediction, text="Enter an opponent to see an estimate.", font=("Helvetica", 13), wraplength=700)
        self.pred_result.pack(anchor="w", pady=20)
        ttk.Label(self.prediction, text="This is a simple educational estimate based on your recorded win rate and the difference between your average self-rating and the opponent rating. It is not a guaranteed prediction.",
                  wraplength=760).pack(anchor="w", pady=8)

    def show_prediction(self):
        try:
            name = self.pred_name.get().strip() or "Opponent"
            rating = float(self.pred_rating.get())
            if not 1 <= rating <= 10:
                raise ValueError("Rating must be from 1 to 10.")
            pct, count, own_avg = logic.predict(name, rating)
            self.pred_result.config(text=f"Estimated chance of winning against {name}: {pct}%\nBased on {count} recorded match(es); your average self-rating is {own_avg:.1f}/10.")
        except Exception as exc:
            messagebox.showerror("Invalid estimate", str(exc))

    def build_player_stats(self):
        ttk.Label(
            self.players,
            text="Pacific Women's Tennis — 2025–26 Player Statistics",
            font=("Helvetica", 16, "bold")
        ).pack(anchor="w", pady=(0, 10))

        ttk.Label(
            self.players,
            text="Official individual season records. These are player results, not ratings."
        ).pack(anchor="w", pady=(0, 10))

        columns = ("player", "singles", "doubles")
        self.player_tree = ttk.Treeview(
            self.players, columns=columns, show="headings", height=15
        )

        self.player_tree.heading("player", text="Player")
        self.player_tree.heading("singles", text="Singles W-L")
        self.player_tree.heading("doubles", text="Doubles W-L")

        self.player_tree.column("player", width=240, anchor="w")
        self.player_tree.column("singles", width=140, anchor="center")
        self.player_tree.column("doubles", width=140, anchor="center")

        self.player_tree.pack(fill="both", expand=True)

        ttk.Label(
            self.players,
            text="Source: pacifictigers.com — 2025–26 Women's Tennis Statistics"
        ).pack(anchor="w", pady=10)

        for player in player_stats.get_player_stats():
            self.player_tree.insert(
                "", "end",
                values=(
                    player["player_name"],
                    f'{player["singles_wins"]}-{player["singles_losses"]}',
                    f'{player["doubles_wins"]}-{player["doubles_losses"]}'
                )
            )

    def refresh(self):
        stats = logic.get_stats()
        self.stat_labels["total"].config(text=str(stats["total"]))
        self.stat_labels["wins"].config(text=str(stats["wins"]))
        self.stat_labels["losses"].config(text=str(stats["losses"]))
        self.stat_labels["win_pct"].config(text=f'{stats["win_pct"]:.0f}%')
        self.avg_label.config(text=f'Average self-rating: {stats["avg_rating"]:.1f}/10' if stats["avg_rating"] is not None else "Average self-rating: —")
        for item in self.tree.get_children():
            self.tree.delete(item)
        for m in logic.get_matches():
            self.tree.insert("", "end", values=(m["played_on"], m["opponent"], m["result"], m["score"], m["my_rating"], m["opponent_rating"]))
