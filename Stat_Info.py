import os
import json
import pandas as pd
import matplotlib.pyplot as plt
from tkinter import ttk, messagebox, StringVar, IntVar, Entry, Text, END, Checkbutton, BooleanVar
import tkinter as tk
from datetime import datetime

#удачи дебажить это дерьмо ^_^
#йоу, я тут старался над этой прогой, если есть желание буду рад получить благодарность ^_^
#дс: mazay_1_14_2
#ск: TheFJK
#github: https://github.com/mazay1142


player_data = {}
Fun_mode = False

class GameStatsAnalyzer:
    def __init__(self, root):
        self.root = root
        self.root.title("Анализатор статистики игры")
        self.root.geometry("1320x750") #хз, могут быть баги с окном, изменить если нужно

        #Переменные для статы
        self.date_var = StringVar(value=datetime.now().strftime("%d.%m.%Y"))
        self.stage_var = IntVar(value=1)
        self.present_var = BooleanVar(value=True)
        self.nick_var = StringVar()
        self.kills_var = IntVar(value=0)
        self.deaths_var = IntVar(value=0)
        self.help_var = IntVar(value=0)
        self.money_var = IntVar(value=0)
        self.score_var = IntVar(value=0)
        self.rank_var = StringVar(value="Сержант")

        #Переменные для чекбоксов
        self.show_kills = BooleanVar(value=True)
        self.show_deaths = BooleanVar(value=True)
        self.show_score = BooleanVar(value=True)

        self.create_widgets()

    def create_widgets(self):
        input_frame = tk.Frame(self.root)
        input_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Label(input_frame, text="Дата (ДД.ММ.ГГГГ):").grid(row=0, column=0, sticky=tk.W)
        Entry(input_frame, textvariable=self.date_var, width=12).grid(row=0, column=1, padx=5)

        tk.Label(input_frame, text="Этап (1-3):").grid(row=0, column=2, sticky=tk.W)
        stage_combo = ttk.Combobox(input_frame, textvariable=self.stage_var, values=[1, 2, 3], width=5, state="readonly")
        stage_combo.grid(row=0, column=3, padx=5)

        tk.Label(input_frame, text="Был на КВ:").grid(row=0, column=4, sticky=tk.W)
        Checkbutton(input_frame, variable=self.present_var).grid(row=0, column=5, sticky=tk.W)

        tk.Label(input_frame, text="Ник:").grid(row=0, column=6, sticky=tk.W)
        Entry(input_frame, textvariable=self.nick_var, width=15).grid(row=0, column=7, padx=5)

        tk.Label(input_frame, text="Убийства:").grid(row=0, column=8, sticky=tk.W)
        Entry(input_frame, textvariable=self.kills_var, width=5).grid(row=0, column=9, padx=5)

        tk.Label(input_frame, text="Смерти:").grid(row=0, column=10, sticky=tk.W)
        Entry(input_frame, textvariable=self.deaths_var, width=5).grid(row=0, column=11, padx=5)

        tk.Label(input_frame, text="Помощь:").grid(row=0, column=12, sticky=tk.W)
        Entry(input_frame, textvariable=self.help_var, width=5).grid(row=0, column=13, padx=5)

        tk.Label(input_frame, text="Казна:").grid(row=0, column=14, sticky=tk.W)
        Entry(input_frame, textvariable=self.money_var, width=8).grid(row=0, column=15, padx=5)

        tk.Label(input_frame, text="Счёт:").grid(row=0, column=16, sticky=tk.W)
        Entry(input_frame, textvariable=self.score_var, width=8).grid(row=0, column=17, padx=5)

        tk.Label(input_frame, text="Ранг:").grid(row=0, column=18, sticky=tk.W)
        stage_combo = ttk.Combobox(input_frame, textvariable=self.rank_var, values=["Запас", "Боец", "Сержант", "Офицер", "Полковник", "Лидер"], width=10,state="readonly")
        stage_combo.grid(row=0, column=19, padx=5)

        tk.Button(input_frame, text="Добавить запись", command=self.add_manual_entry).grid(row=0, column=20, padx=10)

        #Чекбоксы для показателей
        check_frame = tk.Frame(self.root)
        check_frame.pack(fill=tk.X, padx=10, pady=5)

        Checkbutton(check_frame, text="Убийства", variable=self.show_kills).pack(side=tk.LEFT, padx=5)
        Checkbutton(check_frame, text="Смерти", variable=self.show_deaths).pack(side=tk.LEFT, padx=5)
        Checkbutton(check_frame, text="Счёт", variable=self.show_score).pack(side=tk.LEFT, padx=5)

        #Список игроков
        player_frame = tk.Frame(self.root)
        player_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Label(player_frame, text="Выберите игрока:").pack(side=tk.LEFT)
        self.selected_player = StringVar()
        self.player_combo = ttk.Combobox(player_frame, textvariable=self.selected_player, state="readonly")
        self.player_combo.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        tk.Button(player_frame, text="Показать график", command=self.show_graph).pack(side=tk.LEFT, padx=5)
        tk.Button(player_frame, text="Показать средние", command=self.show_averages).pack(side=tk.LEFT, padx=5)

        #для графика
        self.canvas_frame = tk.Frame(self.root)
        self.canvas_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        #Лог
        self.log_text = Text(self.root, height=10, state='disabled')
        self.log_text.pack(fill=tk.X, padx=10, pady=5)

        #Загрузка истории
        self.load_history()
        self.update_player_list()

    def log(self, msg):
        self.log_text.config(state='normal')
        self.log_text.insert(END, msg + "\n")
        self.log_text.see(END)
        self.log_text.config(state='disabled')

    def add_manual_entry(self):
        date_str = self.date_var.get().strip()
        stage = self.stage_var.get()
        present = self.present_var.get()
        nick = self.nick_var.get().strip()

        if not nick:
            messagebox.showerror("Ошибка", "Введите ник игрока!")
            return
        if not date_str or not self.is_valid_date(date_str):
            messagebox.showerror("Ошибка", "Введите дату в формате ДД.ММ.ГГГГ")
            return
        if stage not in [1, 2, 3]:
            messagebox.showerror("Ошибка", "Этап должен быть 1, 2 или 3")
            return

        try:
            kills = self.kills_var.get() if present else 0
            deaths = self.deaths_var.get() if present else 0
            help_count = self.help_var.get() if present else 0
            money = self.money_var.get() if present else 0
            score = self.score_var.get() if present else 0
            rank = self.rank_var.get().strip()

            if nick not in player_data:
                player_data[nick] = []

            player_data[nick].append({
                "date": date_str,
                "stage": stage,
                "present": present,
                "kills": kills,
                "deaths": deaths,
                "help": help_count,
                "money": money,
                "score": score,
                "rank": rank
            })

            self.save_history()
            self.update_player_list()
            status = "был" if present else "не был"
            self.log(f"Добавлена запись: {nick} | {date_str} (Этап {stage}, {status})")

            #Очистка полей
            self.nick_var.set("")
            self.kills_var.set(0)
            self.deaths_var.set(0)
            self.help_var.set(0)
            self.money_var.set(0)
            self.score_var.set(0)
            self.rank_var.set("Сержант")
            self.present_var.set(True)

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось добавить запись: {e}")

    def is_valid_date(self, date_str):
        try:
            datetime.strptime(date_str, "%d.%m.%Y")
            return True
        except ValueError:
            return False

    def file_path(self):
        dirr = os.path.dirname(os.path.abspath(__file__))
        return os.path.join(dirr, "player_history.json")

    def save_history(self):
        path = self.file_path()
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(player_data, f, indent=2, ensure_ascii=False)

    def load_history(self):
        path = self.file_path()
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                global player_data
                player_data = json.load(f)

    def update_player_list(self):
        players = list(player_data.keys())
        if not players:
            self.player_combo['values'] = ["<нет игроков>"]
            self.selected_player.set("<нет игроков>")
            self.log("Нет игроков. Добавьте первую запись вручную.")
        else:
            self.player_combo['values'] = players
            self.selected_player.set(players[0])

    def show_averages(self):
        nick = self.selected_player.get()
        if not nick or nick not in player_data:
            messagebox.showwarning("Предупреждение", "Выберите игрока!")
            return

        data = player_data[nick]
        df = pd.DataFrame(data)

        if df.empty:
            self.log(f"Нет данных для {nick}")
            return

        #фильтр для поля "present"
        df_present = df[df['present']].copy()

        if df_present.empty:
            self.log(f"Нет записей, где {nick} был на КВ")
            return

        #КД
        df_present['kd'] = df_present.apply(
            lambda row: (row['kills'] / row['deaths']) if row['deaths'] > 0 else float('inf'), axis=1)

        #Среднее за всё время
        avg_kills = df_present['kills'].mean()
        avg_deaths = df_present['deaths'].mean()
        avg_help = df_present['help'].mean()
        avg_money = df_present['money'].mean()
        avg_score = df_present['score'].mean()
        avg_kd = df_present['kd'].replace([float('inf')], None).dropna().mean()

        #Среднее по дням
        daily_agg = df_present.groupby('date').agg({
            'kills': 'sum',
            'deaths': 'sum',
            'help': 'sum',
            'money': 'mean',
            'score': 'mean'
        })
        daily_avg = daily_agg.mean()
        #Средний K/D по дням
        daily_kd = daily_agg.apply(lambda row: (row['kills'] / row['deaths']) if row['deaths'] > 0 else float('inf'), axis=1).replace([float('inf')], None).dropna().mean()

        stage_agg = df_present.groupby('stage').agg({
            'kills': 'sum',
            'deaths': 'sum',
            'help': 'sum',
            'money': 'mean',
            'score': 'mean'
        })

        stage_kd = stage_agg.apply(lambda row: (row['kills'] / row['deaths']) if row['deaths'] > 0 else float('inf'),axis=1)

        self.log("=" * 60)
        self.log(f"СРЕДНИЕ ПОКАЗАТЕЛИ ИГРОКА: {nick}")
        self.log("=" * 60)
        self.log(f"Всего записей: {len(df)}, из них был на КВ: {len(df_present)}")
        self.log(f"Диапазон дат: {df_present['date'].min()} — {df_present['date'].max()}")
        self.log("-" * 40)
        self.log(f"Среднее за всё время:")
        self.log(f"  Убийства: {avg_kills:.1f}")
        self.log(f"  Смерти: {avg_deaths:.1f}")
        self.log(f"  K/D: {avg_kd:.2f}" if pd.notna(avg_kd) else "  K/D: слыш, хуле такой умный блять, иди нормальный кд сделай пиздовыхрюк, как я тебе блять на ноль разделю? мог бы и сдохнуть для приличия (нет смертей)")
        self.log(f"  Помощь: {avg_help:.1f}")
        self.log(f"  Казна: {avg_money:.0f}")
        self.log(f"  Счёт: {avg_score:.0f}")
        self.log("-" * 40)
        self.log(f"Среднее за день:")
        self.log(f"  Убийства: {daily_avg['kills']:.1f}")
        self.log(f"  Смерти: {daily_avg['deaths']:.1f}")
        self.log(f"  K/D: {daily_kd:.2f}" if pd.notna(daily_kd) else "  K/D: слыш, хуле такой умный блять, иди нормальный кд сделай пиздовыхрюк, как я тебе блять на ноль разделю? мог бы и сдохнуть для приличия (нет смертей)")
        self.log(f"  Помощь: {daily_avg['help']:.1f}")
        self.log(f"  Казна: {daily_avg['money']:.0f}")
        self.log(f"  Счёт: {daily_avg['score']:.0f}")
        self.log("-" * 40)
        self.log(f"Среднее по этапам:")
        for stage in [1, 2, 3]:
            if stage in stage_agg.index:
                row = stage_agg.loc[stage]
                kd_val = stage_kd.loc[stage]
                kd_str = f"{kd_val:.2f}" if pd.notna(kd_val) and kd_val != float('inf') else "слыш, хуле такой умный блять, иди нормальный кд сделай пиздовыхрюк, как я тебе блять на ноль разделю? мог бы и сдохнуть для приличия (нет смертей)"
                self.log(
                    f"  Этап {stage}: У={row['kills']:.1f}, С={row['deaths']:.1f}, K/D={kd_str}, Помощь={row['help']:.1f}, Казна={row['money']:.0f}, Счёт={row['score']:.0f}")
        self.log("=" * 60)

    def show_graph(self):
        nick = self.selected_player.get()
        if not nick or nick not in player_data:
            messagebox.showwarning("Предупреждение", "Выберите игрока!")
            return

        data = player_data[nick]
        df = pd.DataFrame(data)

        df = df.copy()

        if df.empty:
            messagebox.showinfo("Информация", f"{nick} не участвовал ни в одном из занесённых боёв.")
            return

        df['datetime'] = pd.to_datetime(df['date'], format='%d.%m.%Y')
        df = df.sort_values(by=['datetime', 'stage']).reset_index(drop=True)
        df['label'] = df.apply(lambda row: f"{row['date'][:5]}\nЭтап {row['stage']}", axis=1)
        fig, ax1 = plt.subplots(figsize=(12, 6))
        ax1.set_xlabel('Дата и Этап')
        plot_anything = False

        #Убийства
        if self.show_kills.get():
            ax1.plot(df.index, df['kills'], color='tab:red', label='Убийства', marker='o', markersize=6)
            plot_anything = True

        #Смерти
        if self.show_deaths.get():
            ax1.plot(df.index, df['deaths'], color='tab:orange', label='Смерти', marker='x', markersize=6)
            plot_anything = True

        ax1.set_ylabel('Убийства / Смерти', color='black')
        ax1.legend(loc='upper left')

        #Счёт
        ax2 = None
        if self.show_score.get():
            ax2 = ax1.twinx()
            if self.show_score.get():
                ax2.plot(df.index, df['score'], color='tab:blue', label='Счёт', linestyle='--', marker='^', markersize=6)
            ax2.set_ylabel('Счёт', color='black')
            ax2.legend(loc='upper right')

        if not plot_anything:
            messagebox.showwarning("Предупреждение", "Выберите хотя бы один показатель для отображения.")
            plt.close(fig)
            return

        ax1.set_xticks(range(len(df)))
        ax1.set_xticklabels(df['label'], rotation=45, ha='center')

        plt.title(f"Статистика игрока: {nick}")
        fig.tight_layout()
        plt.grid(True, alpha=0.3)
        plt.show()

if __name__ == "__main__":
    root = tk.Tk()
    app = GameStatsAnalyzer(root)
    root.mainloop()