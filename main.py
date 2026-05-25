import kivy
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.togglebutton import ToggleButton
from kivy.uix.progressbar import ProgressBar
from kivy.uix.scrollview import ScrollView
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.animation import Animation
from kivy.uix.screenmanager import ScreenManager, Screen, SlideTransition, FadeTransition
from kivy.uix.textinput import TextInput
from kivy.graphics import Color, RoundedRectangle, Rectangle
import time
import random
import json
import os
from datetime import datetime
import hashlib

# Enhanced Color Scheme
BG_PRIMARY = (0.08, 0.08, 0.12, 1)
BG_SECONDARY = (0.12, 0.12, 0.18, 1)
BG_CARD = (0.15, 0.15, 0.22, 1)
BG_HOVER = (0.20, 0.20, 0.28, 1)

# Accent Colors
ACCENT_GOLD = (1, 0.82, 0.25, 1)
ACCENT_CYAN = (0.20, 0.75, 0.90, 1)
ACCENT_PURPLE = (0.65, 0.40, 0.85, 1)
ACCENT_PINK = (0.95, 0.45, 0.65, 1)
ACCENT_ORANGE = (1, 0.55, 0.20, 1)
ACCENT_RED = (0.95, 0.35, 0.35, 1)
ACCENT_GREEN = (0.35, 0.85, 0.45, 1)
ACCENT_BLUE = (0.30, 0.70, 0.95, 1)
ACCENT_TEAL = (0.25, 0.80, 0.70, 1)

# Difficulty Colors
DIFFICULTY_EASY = (0.35, 0.75, 0.35, 1)
DIFFICULTY_NORMAL = (0.30, 0.70, 0.95, 1)
DIFFICULTY_HARD = (0.95, 0.65, 0.25, 1)
DIFFICULTY_EXPERT = (0.85, 0.35, 0.35, 1)

# Text Colors
TEXT_PRIMARY = (1, 1, 1, 1)
TEXT_SECONDARY = (0.80, 0.80, 0.90, 1)
TEXT_DIM = (0.60, 0.60, 0.70, 1)
TEXT_GOLD = (1, 0.82, 0.25, 1)
TEXT_SUCCESS = (0.50, 1, 0.50, 1)
TEXT_WARNING = (1, 0.70, 0.30, 1)
TEXT_ERROR = (1, 0.50, 0.50, 1)

# Set window background
Window.clearcolor = BG_PRIMARY
Window.size = (360, 640)


class AnimatedButton(Button):
    """Custom button with smooth animations and enhanced colors"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.original_color = self.background_color
        self.animating = False
        self.background_normal = ''
        self.background_color = kwargs.get('background_color', BG_CARD)

    def on_press(self):
        if not self.animating:
            self.animating = True
            anim = Animation(background_color=BG_HOVER, duration=0.08)
            anim.start(self)
        return super().on_press()

    def on_release(self):
        if self.animating:
            anim = Animation(background_color=self.original_color, duration=0.08)
            anim.start(self)
            Clock.schedule_once(lambda dt: setattr(self, 'animating', False), 0.1)
        return super().on_release()


class GameSave:
    """Handle saving and loading game state"""

    def __init__(self, username):
        self.username = username
        self.save_file = f'save_{username}.json'

    def save_game(self, game_state):
        try:
            with open(self.save_file, 'w') as f:
                json.dump(game_state, f, indent=2)
            return True
        except:
            return False

    def load_game(self):
        try:
            if os.path.exists(self.save_file):
                with open(self.save_file, 'r') as f:
                    return json.load(f)
        except:
            pass
        return None

    def delete_save(self):
        try:
            if os.path.exists(self.save_file):
                os.remove(self.save_file)
            return True
        except:
            return False

    def has_save(self):
        return os.path.exists(self.save_file)


class UserManager:
    """Manage user authentication and data"""

    def __init__(self):
        self.users_file = 'users.json'
        self.current_user = None
        self.load_users()

    def load_users(self):
        try:
            if os.path.exists(self.users_file):
                with open(self.users_file, 'r') as f:
                    self.users = json.load(f)
            else:
                self.users = {}
        except:
            self.users = {}

    def save_users(self):
        try:
            with open(self.users_file, 'w') as f:
                json.dump(self.users, f, indent=2)
        except:
            pass

    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()

    def register(self, username, password):
        if username in self.users:
            return False, "Username already exists"
        if len(username) < 3:
            return False, "Username must be at least 3 characters"
        if len(password) < 4:
            return False, "Password must be at least 4 characters"

        self.users[username] = {
            'password': self.hash_password(password),
            'created': datetime.now().strftime("%Y-%m-%d %H:%M"),
            'stats': {
                'total_games': 0,
                'wins': 0,
                'losses': 0,
                'draws': 0,
                'total_score': 0
            }
        }
        self.save_users()
        return True, "Registration successful"

    def login(self, username, password):
        if username not in self.users:
            return False, "Username not found"

        if self.users[username]['password'] != self.hash_password(password):
            return False, "Incorrect password"

        self.current_user = username
        return True, f"Welcome back, {username}!"

    def logout(self):
        self.current_user = None
        return True, "Logged out successfully"

    def update_stats(self, score, win_rate, games_played, wins):
        if self.current_user:
            self.users[self.current_user]['stats']['total_games'] = games_played
            self.users[self.current_user]['stats']['wins'] = wins
            self.users[self.current_user]['stats']['total_score'] += score
            self.save_users()

    def get_current_user_stats(self):
        if self.current_user:
            return self.users[self.current_user]['stats']
        return None


class LeaderboardEntry:
    def __init__(self, name, score, difficulty, win_rate, games_played, date):
        self.name = name
        self.score = score
        self.difficulty = difficulty
        self.win_rate = win_rate
        self.games_played = games_played
        self.date = date

    def to_dict(self):
        return {
            'name': self.name,
            'score': self.score,
            'difficulty': self.difficulty,
            'win_rate': self.win_rate,
            'games_played': self.games_played,
            'date': self.date
        }

    @staticmethod
    def from_dict(data):
        return LeaderboardEntry(
            data['name'],
            data['score'],
            data['difficulty'],
            data['win_rate'],
            data['games_played'],
            data['date']
        )


class Leaderboard:
    def __init__(self):
        self.scores = []
        self.load_data()

    def load_data(self):
        try:
            if os.path.exists('leaderboard.json'):
                with open('leaderboard.json', 'r') as f:
                    data = json.load(f)
                    self.scores = [LeaderboardEntry.from_dict(entry) for entry in data]
        except:
            self.scores = []

    def save_data(self):
        try:
            data = [entry.to_dict() for entry in self.scores]
            with open('leaderboard.json', 'w') as f:
                json.dump(data, f, indent=2)
        except:
            pass

    def add_score(self, name, score, difficulty, win_rate, games_played):
        existing = None
        for entry in self.scores:
            if entry.name.lower() == name.lower():
                existing = entry
                break

        if existing:
            if score > existing.score:
                existing.score = score
                existing.difficulty = difficulty
                existing.win_rate = win_rate
                existing.games_played = games_played
                existing.date = datetime.now().strftime("%Y-%m-%d %H:%M")
        else:
            new_entry = LeaderboardEntry(
                name, score, difficulty, win_rate, games_played,
                datetime.now().strftime("%Y-%m-%d %H:%M")
            )
            self.scores.append(new_entry)

        self.scores.sort(key=lambda x: x.score, reverse=True)
        self.scores = self.scores[:15]
        self.save_data()

    def get_top_scores(self):
        return self.scores

    def clear_all(self):
        self.scores = []
        self.save_data()


class GameHistory:
    def __init__(self):
        self.games_played = 0
        self.player_wins = 0
        self.computer_wins = 0
        self.draws = 0
        self.move_times = []
        self.start_time = None
        self.streak = 0
        self.best_streak = 0

    def start_game(self):
        self.start_time = time.time()

    def add_move(self, move_time=0):
        if move_time > 0:
            self.move_times.append(move_time)

    def end_game(self, result):
        self.games_played += 1
        if result == 'player':
            self.player_wins += 1
            self.streak += 1
            if self.streak > self.best_streak:
                self.best_streak = self.streak
        elif result == 'computer':
            self.computer_wins += 1
            self.streak = 0
        else:
            self.draws += 1
            self.streak = 0

        if self.start_time:
            total_time = time.time() - self.start_time
            self.move_times.append(total_time)

    def get_win_rate(self):
        if self.games_played == 0:
            return 0
        return (self.player_wins / self.games_played) * 100

    def get_avg_move_time(self):
        if not self.move_times:
            return 0
        return sum(self.move_times) / len(self.move_times)

    def reset(self):
        self.games_played = 0
        self.player_wins = 0
        self.computer_wins = 0
        self.draws = 0
        self.move_times = []
        self.streak = 0
        self.best_streak = 0


class LoginScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.user_manager = UserManager()
        self.create_ui()

    def create_ui(self):
        main_layout = BoxLayout(orientation='vertical', padding=[20, 30, 20, 30], spacing=15)

        title = Label(
            text='[b][size=32][color=FFD966]TIC-TAC-TOE[/color][/size][/b]\n[size=14][color=CCCCCC]Login to Play[/color][/size]',
            markup=True,
            size_hint=(1, 0.25),
            halign='center'
        )
        main_layout.add_widget(title)

        form = BoxLayout(orientation='vertical', size_hint=(1, 0.4), spacing=10)

        self.username_input = TextInput(
            hint_text='Username',
            size_hint=(1, 0.3),
            multiline=False,
            font_size='14sp',
            background_color=BG_CARD,
            foreground_color=TEXT_PRIMARY,
            cursor_color=ACCENT_CYAN,
            hint_text_color=TEXT_DIM
        )
        form.add_widget(self.username_input)

        self.password_input = TextInput(
            hint_text='Password',
            size_hint=(1, 0.3),
            multiline=False,
            password=True,
            font_size='14sp',
            background_color=BG_CARD,
            foreground_color=TEXT_PRIMARY,
            cursor_color=ACCENT_CYAN,
            hint_text_color=TEXT_DIM
        )
        form.add_widget(self.password_input)

        main_layout.add_widget(form)

        button_container = BoxLayout(orientation='vertical', size_hint=(1, 0.25), spacing=10)

        self.login_btn = AnimatedButton(
            text='LOGIN',
            background_color=ACCENT_GREEN,
            font_size='16sp',
            bold=True,
            size_hint=(1, 0.45),
            color=TEXT_PRIMARY
        )
        self.login_btn.bind(on_press=self.login)
        button_container.add_widget(self.login_btn)

        self.register_btn = AnimatedButton(
            text='REGISTER',
            background_color=ACCENT_BLUE,
            font_size='16sp',
            bold=True,
            size_hint=(1, 0.45),
            color=TEXT_PRIMARY
        )
        self.register_btn.bind(on_press=self.register)
        button_container.add_widget(self.register_btn)

        main_layout.add_widget(button_container)

        self.status_label = Label(
            text='',
            size_hint=(1, 0.1),
            color=TEXT_ERROR,
            font_size='11sp',
            halign='center'
        )
        main_layout.add_widget(self.status_label)

        self.add_widget(main_layout)

    def login(self, instance):
        username = self.username_input.text.strip()
        password = self.password_input.text

        if not username or not password:
            self.status_label.text = 'Please enter username and password'
            return

        success, message = self.user_manager.login(username, password)
        self.status_label.text = message
        self.status_label.color = TEXT_SUCCESS if success else TEXT_ERROR

        if success:
            main_menu = self.manager.get_screen('menu')
            main_menu.set_user(username)
            self.manager.transition = SlideTransition(direction='left')
            self.manager.current = 'menu'

    def register(self, instance):
        username = self.username_input.text.strip()
        password = self.password_input.text

        if not username or not password:
            self.status_label.text = 'Please enter username and password'
            return

        success, message = self.user_manager.register(username, password)
        self.status_label.text = message
        self.status_label.color = TEXT_SUCCESS if success else TEXT_ERROR

        if success:
            self.user_manager.login(username, password)
            main_menu = self.manager.get_screen('menu')
            main_menu.set_user(username)
            self.manager.transition = SlideTransition(direction='left')
            self.manager.current = 'menu'


class MainMenuScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.selected_difficulty = 'normal'
        self.user_manager = UserManager()
        self.current_user = None
        self.create_ui()

    def set_user(self, username):
        self.current_user = username
        self.update_user_display()
        self.check_saved_game()

    def update_user_display(self):
        if self.current_user:
            self.user_label.text = f'User: {self.current_user}'
            self.user_label.color = ACCENT_CYAN
        else:
            self.user_label.text = 'Not logged in'
            self.user_label.color = TEXT_DIM

    def check_saved_game(self):
        if self.current_user:
            game_save = GameSave(self.current_user)
            if game_save.has_save():
                self.load_btn.disabled = False
                self.load_btn.background_color = ACCENT_GREEN
                self.load_btn.text = 'LOAD SAVE'
                self.load_btn.color = TEXT_PRIMARY
            else:
                self.load_btn.disabled = True
                self.load_btn.background_color = BG_CARD
                self.load_btn.text = 'NO SAVE'
                self.load_btn.color = TEXT_DIM

    def create_ui(self):
        main_layout = BoxLayout(orientation='vertical', padding=[15, 10, 15, 10], spacing=8)

        self.title = Label(
            text='[b][size=32][color=FFD966]TIC-TAC-TOE[/color][/size][/b]',
            markup=True,
            size_hint=(1, 0.1),
            halign='center',
            valign='middle'
        )
        main_layout.add_widget(self.title)

        self.user_label = Label(
            text='Not logged in',
            size_hint=(1, 0.05),
            font_size='10sp',
            halign='center'
        )
        main_layout.add_widget(self.user_label)

        subtitle = Label(
            text='[size=10][color=AAAAAA]Professional Edition[/color][/size]',
            markup=True,
            size_hint=(1, 0.04),
            halign='center'
        )
        main_layout.add_widget(subtitle)

        diff_header = Label(
            text='[b][color=CCCCCC]DIFFICULTY[/color][/b]',
            markup=True,
            size_hint=(1, 0.06),
            font_size='12sp',
            halign='center'
        )
        main_layout.add_widget(diff_header)

        self.difficulty_grid = GridLayout(cols=2, size_hint=(1, 0.22), spacing=6, padding=[5, 2, 5, 2])
        difficulties = [
            ('EASY', 'easy', DIFFICULTY_EASY),
            ('NORMAL', 'normal', DIFFICULTY_NORMAL),
            ('HARD', 'hard', DIFFICULTY_HARD),
            ('EXPERT', 'expert', DIFFICULTY_EXPERT)
        ]

        self.difficulty_btns = []
        for text, level, color in difficulties:
            btn = AnimatedButton(
                text=text,
                size_hint=(1, 1),
                background_color=color if level == 'normal' else BG_CARD,
                color=TEXT_PRIMARY,
                font_size='12sp',
                bold=True
            )
            btn.level = level
            btn.bind(on_press=self.select_difficulty)
            self.difficulty_grid.add_widget(btn)
            self.difficulty_btns.append(btn)

        main_layout.add_widget(self.difficulty_grid)

        self.selected_diff = Label(
            text='[color=6BA6FF]Current: NORMAL[/color]',
            markup=True,
            size_hint=(1, 0.05),
            font_size='9sp',
            halign='center'
        )
        main_layout.add_widget(self.selected_diff)

        stats_header = Label(
            text='[b][color=CCCCCC]TOP PLAYER[/color][/b]',
            markup=True,
            size_hint=(1, 0.05),
            font_size='10sp',
            halign='center'
        )
        main_layout.add_widget(stats_header)

        self.stats_label = Label(
            text='No scores yet',
            size_hint=(1, 0.05),
            color=TEXT_DIM,
            font_size='9sp',
            halign='center'
        )
        main_layout.add_widget(self.stats_label)

        self.update_stats()

        button_container = BoxLayout(orientation='vertical', size_hint=(1, 0.4), spacing=8)

        row1 = BoxLayout(spacing=8, size_hint=(1, 0.25))
        self.start_btn = AnimatedButton(
            text='NEW GAME',
            background_color=ACCENT_GREEN,
            font_size='12sp',
            bold=True,
            color=TEXT_PRIMARY
        )
        self.start_btn.bind(on_press=self.start_game)
        row1.add_widget(self.start_btn)

        self.load_btn = AnimatedButton(
            text='NO SAVE',
            background_color=BG_CARD,
            font_size='10sp',
            bold=True,
            color=TEXT_DIM,
            disabled=True
        )
        self.load_btn.bind(on_press=self.load_saved_game)
        row1.add_widget(self.load_btn)

        button_container.add_widget(row1)

        row2 = BoxLayout(spacing=8, size_hint=(1, 0.25))
        self.leaderboard_btn = AnimatedButton(
            text='LEADERBOARD',
            background_color=ACCENT_PURPLE,
            font_size='10sp',
            bold=True,
            color=TEXT_PRIMARY
        )
        self.leaderboard_btn.bind(on_press=self.show_leaderboard)
        row2.add_widget(self.leaderboard_btn)

        self.instructions_btn = AnimatedButton(
            text='HELP',
            background_color=ACCENT_CYAN,
            font_size='12sp',
            bold=True,
            color=TEXT_PRIMARY
        )
        self.instructions_btn.bind(on_press=self.show_instructions)
        row2.add_widget(self.instructions_btn)

        button_container.add_widget(row2)

        row3 = BoxLayout(spacing=8, size_hint=(1, 0.25))
        self.logout_btn = AnimatedButton(
            text='LOGOUT',
            background_color=ACCENT_ORANGE,
            font_size='12sp',
            bold=True,
            color=TEXT_PRIMARY
        )
        self.logout_btn.bind(on_press=self.logout)
        row3.add_widget(self.logout_btn)

        self.clear_btn = AnimatedButton(
            text='CLEAR DATA',
            background_color=ACCENT_RED,
            font_size='10sp',
            bold=True,
            color=TEXT_PRIMARY
        )
        self.clear_btn.bind(on_press=self.clear_leaderboard)
        row3.add_widget(self.clear_btn)

        button_container.add_widget(row3)

        main_layout.add_widget(button_container)

        footer = Label(
            text='[size=8][color=666666]Challenge yourself![/color][/size]',
            markup=True,
            size_hint=(1, 0.04),
            halign='center'
        )
        main_layout.add_widget(footer)

        self.add_widget(main_layout)
        self.animate_title()

    def update_stats(self):
        leaderboard = Leaderboard()
        top_scores = leaderboard.get_top_scores()
        if top_scores:
            self.stats_label.text = f'Top: {top_scores[0].name} - {top_scores[0].score} pts'
            self.stats_label.color = TEXT_GOLD
        else:
            self.stats_label.text = 'No scores yet'
            self.stats_label.color = TEXT_DIM

    def animate_title(self):
        def animate(*args):
            anim = Animation(color=(1, 0.9, 0.3, 1), duration=0.8) + \
                   Animation(color=(1, 1, 1, 1), duration=0.8)
            anim.repeat = True
            anim.start(self.title)

        Clock.schedule_once(lambda dt: animate(), 0.5)

    def select_difficulty(self, instance):
        for btn in self.difficulty_btns:
            if btn == instance:
                btn.background_color = instance.background_color
                Clock.schedule_once(lambda dt: self.flash_button(btn), 0.1)
            else:
                btn.background_color = BG_CARD

        self.selected_diff.text = f'[color=6BA6FF]Current: {instance.text}[/color]'
        self.selected_difficulty = instance.level

    def flash_button(self, button):
        original_color = button.background_color
        anim = Animation(background_color=(1, 1, 1, 1), duration=0.1) + \
               Animation(background_color=original_color, duration=0.1)
        anim.start(button)

    def logout(self, instance):
        self.user_manager.logout()
        self.current_user = None
        self.update_user_display()

        content = BoxLayout(orientation='vertical', spacing=10, padding=15)
        content.add_widget(Label(
            text='Logged out successfully!',
            size_hint=(1, 0.7),
            halign='center',
            font_size='14sp',
            color=TEXT_SUCCESS
        ))

        ok_btn = AnimatedButton(
            text='OK',
            size_hint=(1, 0.3),
            background_color=ACCENT_BLUE,
            font_size='12sp',
            color=TEXT_PRIMARY
        )
        content.add_widget(ok_btn)

        popup = Popup(
            title='Logout',
            content=content,
            size_hint=(0.6, 0.3),
            auto_dismiss=False
        )

        def close_popup(instance):
            popup.dismiss()
            self.manager.transition = SlideTransition(direction='right')
            self.manager.current = 'login'

        ok_btn.bind(on_press=close_popup)
        popup.open()

    def load_saved_game(self, instance):
        if not self.current_user:
            return

        game_save = GameSave(self.current_user)
        saved_data = game_save.load_game()

        if saved_data:
            game_screen = self.manager.get_screen('game')
            game_screen.load_game_state(saved_data)
            game_screen.set_user(self.current_user)
            self.manager.transition = SlideTransition(direction='left')
            self.manager.current = 'game'

    def start_game(self, instance):
        if not self.current_user:
            content = BoxLayout(orientation='vertical', spacing=10, padding=15)
            content.add_widget(Label(
                text='Please login first!',
                size_hint=(1, 0.7),
                halign='center',
                font_size='14sp',
                color=TEXT_WARNING
            ))

            ok_btn = AnimatedButton(
                text='OK',
                size_hint=(1, 0.3),
                background_color=ACCENT_BLUE,
                font_size='12sp',
                color=TEXT_PRIMARY
            )
            content.add_widget(ok_btn)

            popup = Popup(
                title='Login Required',
                content=content,
                size_hint=(0.6, 0.3),
                auto_dismiss=False
            )

            def close_popup(instance):
                popup.dismiss()
                self.manager.transition = SlideTransition(direction='right')
                self.manager.current = 'login'

            ok_btn.bind(on_press=close_popup)
            popup.open()
            return

        difficulty = getattr(self, 'selected_difficulty', 'normal')
        game_screen = self.manager.get_screen('game')
        game_screen.set_difficulty(difficulty)
        game_screen.set_user(self.current_user)
        game_screen.start_new_game()
        self.manager.transition = SlideTransition(direction='left')
        self.manager.current = 'game'

    def show_instructions(self, instance):
        content = BoxLayout(orientation='vertical', spacing=8, padding=10)

        instructions_text = """
[color=FFD966][b]HOW TO PLAY[/b][/color]

[color=88AAFF]RULES:[/color]
You are X | Computer is O
Get 3 in a row to win

[color=88AAFF]DIFFICULTY:[/color]
[color=88FF88]EASY[/color] - Random moves
[color=88AAFF]NORMAL[/color] - Balanced
[color=FFAA88]HARD[/color] - Challenging
[color=FF8888]EXPERT[/color] - Perfect play

[color=88AAFF]CONTROLS:[/color]
Click square to place X
PAUSE - Stop game
RESUME - Continue
SAVE - Save current game
NEW GAME - Restart
RESET - Clear scores
STATS - View stats

[color=88AAFF]TIP:[/color]
Block computer's wins
Use corners strategically
        """

        scroll = ScrollView(size_hint=(1, 0.85))
        label = Label(
            text=instructions_text,
            markup=True,
            size_hint=(1, None),
            font_size='11sp',
            halign='left',
            valign='top',
            color=TEXT_SECONDARY,
            text_size=(Window.width * 0.8, None)
        )
        label.bind(texture_size=label.setter('size'))
        scroll.add_widget(label)
        content.add_widget(scroll)

        close_btn = AnimatedButton(
            text='CLOSE',
            size_hint=(1, 0.1),
            background_color=ACCENT_BLUE,
            font_size='12sp',
            color=TEXT_PRIMARY
        )
        content.add_widget(close_btn)

        popup = Popup(
            title='Instructions',
            content=content,
            size_hint=(0.85, 0.7),
            auto_dismiss=False
        )

        close_btn.bind(on_press=popup.dismiss)
        popup.open()

    def show_leaderboard(self, instance):
        content = BoxLayout(orientation='vertical', spacing=5, padding=8)

        title_label = Label(
            text='[b][color=FFD966]LEADERBOARD[/color][/b]',
            markup=True,
            size_hint=(1, 0.08),
            halign='center',
            font_size='14sp'
        )
        content.add_widget(title_label)

        leaderboard = Leaderboard()
        top_scores = leaderboard.get_top_scores()

        scroll = ScrollView(size_hint=(1, 0.8))

        leaderboard_layout = BoxLayout(orientation='vertical', size_hint=(1, None), spacing=3)
        leaderboard_layout.bind(minimum_height=leaderboard_layout.setter('height'))

        header_row = BoxLayout(size_hint=(1, None), height=30, spacing=3)
        headers = ['#', 'NAME', 'SCORE']
        for header in headers:
            lbl = Label(
                text=f'[b]{header}[/b]',
                markup=True,
                size_hint=(1 / 3, 1),
                color=TEXT_GOLD,
                font_size='10sp',
                bold=True
            )
            header_row.add_widget(lbl)
        leaderboard_layout.add_widget(header_row)

        if top_scores:
            for i, entry in enumerate(top_scores[:10], 1):
                row = BoxLayout(size_hint=(1, None), height=28, spacing=3)

                rank_lbl = Label(
                    text=str(i),
                    size_hint=(1 / 3, 1),
                    color=TEXT_GOLD if i <= 3 else TEXT_SECONDARY,
                    font_size='10sp',
                    bold=True if i <= 3 else False
                )
                row.add_widget(rank_lbl)

                name_lbl = Label(
                    text=entry.name[:12],
                    size_hint=(1 / 3, 1),
                    color=TEXT_SECONDARY,
                    font_size='10sp'
                )
                row.add_widget(name_lbl)

                score_lbl = Label(
                    text=str(entry.score),
                    size_hint=(1 / 3, 1),
                    color=TEXT_GOLD,
                    font_size='10sp'
                )
                row.add_widget(score_lbl)

                leaderboard_layout.add_widget(row)
        else:
            empty_label = Label(
                text='No scores yet',
                size_hint=(1, None),
                height=60,
                font_size='11sp',
                color=TEXT_DIM
            )
            leaderboard_layout.add_widget(empty_label)

        scroll.add_widget(leaderboard_layout)
        content.add_widget(scroll)

        close_btn = AnimatedButton(
            text='CLOSE',
            size_hint=(1, 0.1),
            background_color=ACCENT_BLUE,
            font_size='11sp',
            color=TEXT_PRIMARY
        )
        content.add_widget(close_btn)

        popup = Popup(
            title='Leaderboard',
            content=content,
            size_hint=(0.85, 0.75),
            auto_dismiss=False
        )

        close_btn.bind(on_press=popup.dismiss)
        popup.open()

    def clear_leaderboard(self, instance):
        content = BoxLayout(orientation='vertical', spacing=10, padding=15)

        content.add_widget(Label(
            text='Clear all leaderboard data?',
            size_hint=(1, 0.5),
            halign='center',
            font_size='14sp',
            color=TEXT_WARNING
        ))

        button_box = BoxLayout(spacing=10, size_hint=(1, 0.3))

        confirm_btn = AnimatedButton(
            text='YES',
            background_color=ACCENT_RED,
            font_size='12sp',
            color=TEXT_PRIMARY
        )
        cancel_btn = AnimatedButton(
            text='NO',
            background_color=ACCENT_GREEN,
            font_size='12sp',
            color=TEXT_PRIMARY
        )

        button_box.add_widget(confirm_btn)
        button_box.add_widget(cancel_btn)
        content.add_widget(button_box)

        popup = Popup(
            title='Confirm',
            content=content,
            size_hint=(0.6, 0.3),
            auto_dismiss=False
        )

        def confirm(instance):
            leaderboard = Leaderboard()
            leaderboard.clear_all()
            self.update_stats()
            popup.dismiss()

        def cancel(instance):
            popup.dismiss()

        confirm_btn.bind(on_press=confirm)
        cancel_btn.bind(on_press=cancel)
        popup.open()


class GameScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.game_started = False
        self.game_paused = False
        self.board = [''] * 9
        self.current_player = 'X'
        self.game_over = False
        self.player_score = 0
        self.computer_score = 0
        self.difficulty = 'normal'
        self.ai_thinking = False
        self.history = GameHistory()
        self.player_name = "Player"
        self.current_user = None
        self.user_manager = UserManager()
        self.create_ui()

    def set_difficulty(self, difficulty):
        self.difficulty = difficulty
        self.update_difficulty_display()

    def set_user(self, username):
        self.current_user = username
        self.player_name = username
        if self.current_user:
            self.user_label.text = self.current_user[:8]
            self.user_label.color = ACCENT_CYAN
        else:
            self.user_label.text = 'Guest'
            self.user_label.color = TEXT_DIM

    def start_new_game(self):
        self.reset_game_state()
        self.player_score = 0
        self.computer_score = 0
        self.history.reset()
        self.update_stats_display()
        self.start_new_round()

    def save_current_game(self):
        if not self.current_user:
            return False

        game_state = {
            'board': self.board,
            'current_player': self.current_player,
            'game_over': self.game_over,
            'player_score': self.player_score,
            'computer_score': self.computer_score,
            'difficulty': self.difficulty,
            'history': {
                'games_played': self.history.games_played,
                'player_wins': self.history.player_wins,
                'computer_wins': self.history.computer_wins,
                'draws': self.history.draws,
                'streak': self.history.streak,
                'best_streak': self.history.best_streak
            },
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        game_save = GameSave(self.current_user)
        return game_save.save_game(game_state)

    def load_game_state(self, game_state):
        self.board = game_state['board']
        self.current_player = game_state['current_player']
        self.game_over = game_state['game_over']
        self.player_score = game_state['player_score']
        self.computer_score = game_state['computer_score']
        self.difficulty = game_state['difficulty']

        hist = game_state['history']
        self.history.games_played = hist['games_played']
        self.history.player_wins = hist['player_wins']
        self.history.computer_wins = hist['computer_wins']
        self.history.draws = hist['draws']
        self.history.streak = hist['streak']
        self.history.best_streak = hist['best_streak']

        self.update_difficulty_display()
        self.update_stats_display()

        for i, value in enumerate(self.board):
            if value == 'X':
                self.buttons[i].text = 'X'
                self.buttons[i].color = ACCENT_PINK
            elif value == 'O':
                self.buttons[i].text = 'O'
                self.buttons[i].color = ACCENT_BLUE
            else:
                self.buttons[i].text = ''

        self.game_started = True
        self.game_paused = False
        self.ai_thinking = False

        for btn in self.buttons:
            btn.disabled = False

        if self.game_over:
            self.status.text = "GAME OVER"
            self.status.color = TEXT_DIM
        elif self.current_player == 'X':
            self.status.text = "YOUR TURN"
            self.status.color = TEXT_SUCCESS
        else:
            self.status.text = "COMPUTER TURN"
            self.status.color = ACCENT_ORANGE

        self.pause_btn.disabled = False
        self.pause_btn.background_color = ACCENT_ORANGE
        self.resume_btn.disabled = True

        self.status.text = "GAME LOADED!"
        self.status.color = TEXT_SUCCESS
        Clock.schedule_once(lambda dt: self.update_status(), 2)

    def create_ui(self):
        main_layout = BoxLayout(orientation='vertical', padding=[8, 5, 8, 5], spacing=5)

        top_bar = BoxLayout(size_hint=(1, 0.07), spacing=8)

        self.back_btn = AnimatedButton(
            text='BACK',
            size_hint=(0.18, 1),
            background_color=BG_CARD,
            font_size='10sp',
            bold=True,
            color=TEXT_PRIMARY
        )
        self.back_btn.bind(on_press=self.go_back)
        top_bar.add_widget(self.back_btn)

        game_title = Label(
            text='[b][color=FFD966]TIC-TAC-TOE[/color][/b]',
            markup=True,
            size_hint=(0.5, 1),
            font_size='12sp',
            halign='center'
        )
        top_bar.add_widget(game_title)

        self.user_label = Label(
            text='',
            size_hint=(0.32, 1),
            font_size='8sp',
            halign='center'
        )
        top_bar.add_widget(self.user_label)

        main_layout.add_widget(top_bar)

        stats_grid = GridLayout(cols=2, size_hint=(1, 0.16), spacing=5, padding=[5, 2, 5, 2])

        self.diff_indicator = Label(
            text=f'Diff: {self.difficulty.upper()}',
            size_hint=(1, 1),
            font_size='9sp',
            bold=True
        )
        stats_grid.add_widget(self.diff_indicator)

        self.score_label = Label(
            text=f'You:0 Comp:0',
            size_hint=(1, 1),
            color=TEXT_GOLD,
            font_size='10sp',
            bold=True
        )
        stats_grid.add_widget(self.score_label)

        self.win_rate_label = Label(
            text=f'WR:0%',
            size_hint=(1, 1),
            color=TEXT_SUCCESS,
            font_size='9sp'
        )
        stats_grid.add_widget(self.win_rate_label)

        self.streak_label = Label(
            text=f'Streak:0',
            size_hint=(1, 1),
            color=ACCENT_ORANGE,
            font_size='9sp'
        )
        stats_grid.add_widget(self.streak_label)

        main_layout.add_widget(stats_grid)

        self.status = Label(
            text="NEW GAME",
            size_hint=(1, 0.05),
            color=ACCENT_CYAN,
            font_size='10sp',
            bold=True,
            halign='center'
        )
        main_layout.add_widget(self.status)

        self.progress_bar = ProgressBar(
            max=100,
            size_hint=(1, 0.02),
            opacity=0,
            value=0
        )
        main_layout.add_widget(self.progress_bar)

        self.create_board()
        main_layout.add_widget(self.grid)

        controls_container = BoxLayout(orientation='vertical', size_hint=(1, 0.28), spacing=5)

        row1 = BoxLayout(spacing=6, size_hint=(1, 0.32))

        self.new_btn = AnimatedButton(
            text='NEW',
            background_color=ACCENT_BLUE,
            font_size='11sp',
            bold=True,
            color=TEXT_PRIMARY
        )
        self.new_btn.bind(on_press=self.new_game)
        row1.add_widget(self.new_btn)

        self.save_btn = AnimatedButton(
            text='SAVE',
            background_color=ACCENT_GREEN,
            font_size='11sp',
            bold=True,
            color=TEXT_PRIMARY
        )
        self.save_btn.bind(on_press=self.save_game)
        row1.add_widget(self.save_btn)

        self.pause_btn = AnimatedButton(
            text='PAUSE',
            background_color=ACCENT_ORANGE,
            font_size='11sp',
            bold=True,
            color=TEXT_PRIMARY
        )
        self.pause_btn.bind(on_press=self.pause_game)
        row1.add_widget(self.pause_btn)

        controls_container.add_widget(row1)

        row2 = BoxLayout(spacing=6, size_hint=(1, 0.32))

        self.resume_btn = AnimatedButton(
            text='RESUME',
            background_color=ACCENT_GREEN,
            font_size='11sp',
            bold=True,
            color=TEXT_PRIMARY
        )
        self.resume_btn.bind(on_press=self.resume_game)
        self.resume_btn.disabled = True
        self.resume_btn.background_color = BG_CARD
        row2.add_widget(self.resume_btn)

        self.stats_btn = AnimatedButton(
            text='STATS',
            background_color=ACCENT_PURPLE,
            font_size='11sp',
            bold=True,
            color=TEXT_PRIMARY
        )
        self.stats_btn.bind(on_press=self.show_stats)
        row2.add_widget(self.stats_btn)

        self.reset_btn = AnimatedButton(
            text='RESET',
            background_color=ACCENT_RED,
            font_size='11sp',
            bold=True,
            color=TEXT_PRIMARY
        )
        self.reset_btn.bind(on_press=self.reset_game)
        row2.add_widget(self.reset_btn)

        controls_container.add_widget(row2)

        row3 = BoxLayout(spacing=6, size_hint=(1, 0.32))

        self.leaderboard_btn = AnimatedButton(
            text='RANK',
            background_color=ACCENT_PURPLE,
            font_size='11sp',
            bold=True,
            color=TEXT_PRIMARY
        )
        self.leaderboard_btn.bind(on_press=self.show_leaderboard)
        row3.add_widget(self.leaderboard_btn)

        controls_container.add_widget(row3)

        main_layout.add_widget(controls_container)

        self.add_widget(main_layout)

    def create_board(self):
        self.grid = GridLayout(cols=3, spacing=8, padding=[10, 5, 10, 5], size_hint=(1, 0.38))

        self.buttons = []
        for i in range(9):
            btn = AnimatedButton(
                text='',
                font_size='42sp',
                background_color=BG_CARD,
                disabled=True,
                color=TEXT_PRIMARY,
                bold=True
            )
            btn.bind(on_press=lambda x, pos=i: self.button_click(pos))
            self.grid.add_widget(btn)
            self.buttons.append(btn)

    def save_game(self, instance):
        if not self.game_started:
            self.status.text = "No game to save"
            self.status.color = TEXT_WARNING
            return

        if self.save_current_game():
            self.status.text = "GAME SAVED!"
            self.status.color = TEXT_SUCCESS
            Clock.schedule_once(lambda dt: self.update_status(), 2)
        else:
            self.status.text = "Save failed!"
            self.status.color = TEXT_ERROR
            Clock.schedule_once(lambda dt: self.update_status(), 2)

    def update_difficulty_display(self):
        diff_colors = {
            'easy': DIFFICULTY_EASY,
            'normal': DIFFICULTY_NORMAL,
            'hard': DIFFICULTY_HARD,
            'expert': DIFFICULTY_EXPERT
        }
        color = diff_colors.get(self.difficulty, ACCENT_CYAN)
        self.diff_indicator.text = f'[color={color[0]:.1f},{color[1]:.1f},{color[2]:.1f},1]Diff: {self.difficulty.upper()}[/color]'
        self.diff_indicator.markup = True

    def update_stats_display(self):
        self.score_label.text = f'You:{self.player_score} Comp:{self.computer_score}'
        self.win_rate_label.text = f'WR:{self.history.get_win_rate():.0f}%'
        self.streak_label.text = f'Streak:{self.history.streak}'

    def pause_game(self, instance):
        if self.game_started and not self.game_over and not self.game_paused:
            self.game_paused = True
            self.status.text = "PAUSED"
            self.status.color = TEXT_WARNING
            self.pause_btn.disabled = True
            self.pause_btn.background_color = BG_CARD
            self.resume_btn.disabled = False
            self.resume_btn.background_color = ACCENT_GREEN

            for btn in self.buttons:
                btn.disabled = True

    def resume_game(self, instance):
        if self.game_started and not self.game_over and self.game_paused:
            self.game_paused = False
            self.status.text = "PLAY"
            self.status.color = ACCENT_CYAN
            self.pause_btn.disabled = False
            self.pause_btn.background_color = ACCENT_ORANGE
            self.resume_btn.disabled = True
            self.resume_btn.background_color = BG_CARD

            if self.current_player == 'X' and not self.ai_thinking:
                for btn in self.buttons:
                    if btn.text == '':
                        btn.disabled = False

    def go_back(self, instance):
        if self.game_started and not self.game_over:
            content = BoxLayout(orientation='vertical', spacing=10, padding=15)
            content.add_widget(Label(
                text='Game in progress. Save before leaving?',
                size_hint=(1, 0.5),
                halign='center',
                font_size='12sp',
                color=TEXT_WARNING
            ))

            button_box = BoxLayout(spacing=10, size_hint=(1, 0.4))

            save_btn = AnimatedButton(
                text='SAVE & EXIT',
                background_color=ACCENT_GREEN,
                font_size='11sp',
                color=TEXT_PRIMARY
            )
            exit_btn = AnimatedButton(
                text='EXIT',
                background_color=ACCENT_RED,
                font_size='11sp',
                color=TEXT_PRIMARY
            )
            cancel_btn = AnimatedButton(
                text='CANCEL',
                background_color=ACCENT_BLUE,
                font_size='11sp',
                color=TEXT_PRIMARY
            )

            button_box.add_widget(save_btn)
            button_box.add_widget(exit_btn)
            button_box.add_widget(cancel_btn)
            content.add_widget(button_box)

            popup = Popup(
                title='Save Game',
                content=content,
                size_hint=(0.8, 0.35),
                auto_dismiss=False
            )

            def save_and_exit(instance):
                self.save_current_game()
                popup.dismiss()
                self.reset_game_state()
                self.manager.transition = SlideTransition(direction='right')
                self.manager.current = 'menu'

            def just_exit(instance):
                popup.dismiss()
                self.reset_game_state()
                self.manager.transition = SlideTransition(direction='right')
                self.manager.current = 'menu'

            def cancel(instance):
                popup.dismiss()

            save_btn.bind(on_press=save_and_exit)
            exit_btn.bind(on_press=just_exit)
            cancel_btn.bind(on_press=cancel)
            popup.open()
        else:
            self.reset_game_state()
            self.manager.transition = SlideTransition(direction='right')
            self.manager.current = 'menu'

    def reset_game_state(self):
        self.game_started = False
        self.game_paused = False
        self.board = [''] * 9
        self.current_player = 'X'
        self.game_over = False
        self.ai_thinking = False

        for btn in self.buttons:
            btn.text = ''
            btn.disabled = True
            btn.background_color = BG_CARD

        self.status.text = "NEW GAME"
        self.progress_bar.opacity = 0
        self.pause_btn.disabled = True
        self.resume_btn.disabled = True

    def start_new_round(self):
        self.game_started = True
        self.game_paused = False
        self.board = [''] * 9
        self.game_over = False
        self.ai_thinking = False
        self.current_player = 'X'
        self.history.start_game()

        for btn in self.buttons:
            btn.disabled = False
            btn.text = ''
            btn.background_color = BG_CARD

        self.status.text = "YOUR TURN"
        self.status.color = TEXT_SUCCESS
        self.progress_bar.opacity = 0
        self.pause_btn.disabled = False
        self.pause_btn.background_color = ACCENT_ORANGE
        self.resume_btn.disabled = True
        self.update_stats_display()

    def button_click(self, pos):
        if not self.game_started or self.game_over or self.current_player != 'X':
            return
        if self.ai_thinking or self.game_paused:
            if self.game_paused:
                self.status.text = "PAUSED"
            return
        if self.board[pos] != '':
            return

        move_start = time.time()
        self.make_move(pos, 'X', ACCENT_PINK)
        move_time = time.time() - move_start
        self.history.add_move(move_time)

        if self.check_winner('X'):
            self.end_game('player')
        elif self.check_draw():
            self.end_game('draw')
        else:
            self.current_player = 'O'
            self.ai_thinking = True
            self.status.text = "THINKING"
            self.status.color = ACCENT_ORANGE

            self.progress_bar.opacity = 1
            self.progress_bar.value = 0
            self.update_progress(0)

            delay = 0.4 if self.difficulty == 'easy' else 0.6
            Clock.schedule_once(lambda dt: self.computer_move(), delay)

    def update_progress(self, value):
        if value <= 100 and self.ai_thinking and not self.game_paused:
            self.progress_bar.value = value
            Clock.schedule_once(lambda dt: self.update_progress(value + 20), 0.03)

    def make_move(self, pos, player, color):
        self.board[pos] = player
        self.buttons[pos].text = player
        self.buttons[pos].color = color

        anim = Animation(background_color=BG_HOVER, duration=0.1) + \
               Animation(background_color=BG_CARD, duration=0.1)
        anim.start(self.buttons[pos])

    def computer_move(self):
        if self.game_over or not self.game_started or self.game_paused:
            self.ai_thinking = False
            self.progress_bar.opacity = 0
            return

        move_start = time.time()
        empty = [i for i, v in enumerate(self.board) if v == '']

        if empty:
            move = self.get_ai_move()

            if move is not None and self.board[move] == '':
                self.make_move(move, 'O', ACCENT_BLUE)
                move_time = time.time() - move_start
                self.history.add_move(move_time)

                if self.check_winner('O'):
                    self.end_game('computer')
                elif self.check_draw():
                    self.end_game('draw')
                else:
                    self.current_player = 'X'
                    self.status.text = "YOUR TURN"
                    self.status.color = TEXT_SUCCESS

        self.progress_bar.opacity = 0
        self.ai_thinking = False

    def get_ai_move(self):
        if self.difficulty == 'easy':
            return self.get_random_move()
        elif self.difficulty == 'normal':
            return self.get_smart_move(0.6)
        elif self.difficulty == 'hard':
            return self.get_smart_move(0.85)
        else:
            return self.get_best_move()

    def get_random_move(self):
        empty = [i for i, v in enumerate(self.board) if v == '']
        return random.choice(empty) if empty else None

    def get_smart_move(self, skill_level):
        if random.random() < skill_level:
            return self.get_best_move()
        else:
            return self.get_random_move()

    def get_best_move(self):
        for i in range(9):
            if self.board[i] == '':
                self.board[i] = 'O'
                if self.check_winner('O'):
                    self.board[i] = ''
                    return i
                self.board[i] = ''

        for i in range(9):
            if self.board[i] == '':
                self.board[i] = 'X'
                if self.check_winner('X'):
                    self.board[i] = ''
                    return i
                self.board[i] = ''

        if self.board[4] == '':
            return 4

        corners = [0, 2, 6, 8]
        available_corners = [c for c in corners if self.board[c] == '']
        if available_corners:
            return random.choice(available_corners)

        empty = [i for i, v in enumerate(self.board) if v == '']
        return random.choice(empty) if empty else None

    def check_winner(self, player):
        win_combinations = [
            [0, 1, 2], [3, 4, 5], [6, 7, 8],
            [0, 3, 6], [1, 4, 7], [2, 5, 8],
            [0, 4, 8], [2, 4, 6]
        ]

        for combo in win_combinations:
            if all(self.board[i] == player for i in combo):
                self.highlight_winning_combo(combo)
                return True
        return False

    def highlight_winning_combo(self, combo):
        for i in combo:
            self.buttons[i].background_color = ACCENT_GREEN
            anim = Animation(background_color=ACCENT_GREEN, duration=0.3) + \
                   Animation(background_color=ACCENT_TEAL, duration=0.3)
            anim.repeat = True
            anim.start(self.buttons[i])

    def check_draw(self):
        return '' not in self.board

    def end_game(self, winner):
        self.game_over = True
        self.pause_btn.disabled = True
        self.resume_btn.disabled = True

        if winner == 'player':
            self.player_score += 1
            self.history.end_game('player')
            self.status.text = "YOU WIN!"
            self.status.color = TEXT_SUCCESS
            self.update_stats_display()
            self.save_to_leaderboard()

            if self.current_user:
                self.user_manager.update_stats(self.player_score, self.history.get_win_rate(),
                                               self.history.games_played, self.history.player_wins)
        elif winner == 'computer':
            self.computer_score += 1
            self.history.end_game('computer')
            self.status.text = "COMPUTER WINS"
            self.status.color = TEXT_ERROR
            self.update_stats_display()
        else:
            self.history.end_game('draw')
            self.status.text = "DRAW!"
            self.status.color = TEXT_WARNING
            self.update_stats_display()

        if self.current_user and self.game_started:
            game_save = GameSave(self.current_user)
            game_save.delete_save()

    def save_to_leaderboard(self):
        content = BoxLayout(orientation='vertical', spacing=8, padding=10)

        content.add_widget(Label(
            text=f'Score: {self.player_score}',
            size_hint=(1, 0.2),
            font_size='14sp',
            halign='center',
            color=TEXT_GOLD
        ))

        name_input = TextInput(
            text=self.player_name,
            size_hint=(1, 0.2),
            multiline=False,
            font_size='12sp',
            background_color=BG_CARD,
            foreground_color=TEXT_PRIMARY,
            cursor_color=ACCENT_CYAN
        )
        content.add_widget(name_input)

        button_box = BoxLayout(spacing=8, size_hint=(1, 0.2))

        save_btn = AnimatedButton(
            text='SAVE',
            background_color=ACCENT_GREEN,
            font_size='12sp',
            color=TEXT_PRIMARY
        )
        skip_btn = AnimatedButton(
            text='SKIP',
            background_color=ACCENT_RED,
            font_size='12sp',
            color=TEXT_PRIMARY
        )

        button_box.add_widget(save_btn)
        button_box.add_widget(skip_btn)
        content.add_widget(button_box)

        popup = Popup(
            title='Save Score',
            content=content,
            size_hint=(0.7, 0.4),
            auto_dismiss=False
        )

        def save_score(instance):
            name = name_input.text if name_input.text.strip() else "Player"
            self.player_name = name
            leaderboard = Leaderboard()
            win_rate = self.history.get_win_rate()
            leaderboard.add_score(name, self.player_score, self.difficulty, win_rate, self.history.games_played)
            popup.dismiss()
            self.status.text = "SAVED!"
            self.status.color = TEXT_SUCCESS
            Clock.schedule_once(lambda dt: self.update_status(), 1.5)

        def skip_save(instance):
            popup.dismiss()

        save_btn.bind(on_press=save_score)
        skip_btn.bind(on_press=skip_save)
        popup.open()

    def update_status(self):
        if not self.game_over and self.game_started and not self.ai_thinking and not self.game_paused:
            if self.current_player == 'X':
                self.status.text = "YOUR TURN"
                self.status.color = TEXT_SUCCESS

    def new_game(self, instance):
        if not self.game_started:
            self.start_new_round()
        else:
            if self.game_started and not self.game_over:
                content = BoxLayout(orientation='vertical', spacing=10, padding=15)
                content.add_widget(Label(
                    text='Save current game before starting new?',
                    size_hint=(1, 0.5),
                    halign='center',
                    font_size='12sp',
                    color=TEXT_WARNING
                ))

                button_box = BoxLayout(spacing=10, size_hint=(1, 0.4))

                save_btn = AnimatedButton(
                    text='SAVE & NEW',
                    background_color=ACCENT_GREEN,
                    font_size='11sp',
                    color=TEXT_PRIMARY
                )
                new_btn = AnimatedButton(
                    text='NEW GAME',
                    background_color=ACCENT_RED,
                    font_size='11sp',
                    color=TEXT_PRIMARY
                )
                cancel_btn = AnimatedButton(
                    text='CANCEL',
                    background_color=ACCENT_BLUE,
                    font_size='11sp',
                    color=TEXT_PRIMARY
                )

                button_box.add_widget(save_btn)
                button_box.add_widget(new_btn)
                button_box.add_widget(cancel_btn)
                content.add_widget(button_box)

                popup = Popup(
                    title='New Game',
                    content=content,
                    size_hint=(0.8, 0.35),
                    auto_dismiss=False
                )

                def save_and_new(instance):
                    self.save_current_game()
                    popup.dismiss()
                    self.start_new_round()

                def just_new(instance):
                    if self.current_user:
                        game_save = GameSave(self.current_user)
                        game_save.delete_save()
                    popup.dismiss()
                    self.start_new_round()

                def cancel(instance):
                    popup.dismiss()

                save_btn.bind(on_press=save_and_new)
                new_btn.bind(on_press=just_new)
                cancel_btn.bind(on_press=cancel)
                popup.open()
            else:
                self.start_new_round()

    def reset_game(self, instance):
        self.player_score = 0
        self.computer_score = 0
        self.history.reset()

        self.update_stats_display()
        self.new_game(instance)

        self.status.text = "RESET"
        self.status.color = TEXT_WARNING
        Clock.schedule_once(lambda dt: self.update_status(), 1.5)

    def show_stats(self, instance):
        content = BoxLayout(orientation='vertical', spacing=8, padding=10)

        stats_text = f"""
[center][b][color=FFD966]GAME STATISTICS[/color][/b][/center]

[color=88AAFF]Games:[/color] {self.history.games_played}
[color=88AAFF]Wins:[/color] {self.history.player_wins}
[color=88AAFF]Losses:[/color] {self.history.computer_wins}
[color=88AAFF]Draws:[/color] {self.history.draws}
[color=88AAFF]Win Rate:[/color] {self.history.get_win_rate():.1f}%

[color=88AAFF]Streak:[/color] {self.history.streak}
[color=88AAFF]Best Streak:[/color] {self.history.best_streak}

[color=88AAFF]Difficulty:[/color] {self.difficulty.upper()}
[color=88AAFF]Scores:[/color] You {self.player_score} - Comp {self.computer_score}
        """

        label = Label(
            text=stats_text,
            markup=True,
            size_hint=(1, 0.85),
            font_size='11sp',
            halign='left',
            valign='top',
            color=TEXT_SECONDARY,
            text_size=(Window.width * 0.7, None)
        )
        content.add_widget(label)

        close_btn = AnimatedButton(
            text='CLOSE',
            size_hint=(1, 0.1),
            background_color=ACCENT_BLUE,
            font_size='12sp',
            color=TEXT_PRIMARY
        )
        content.add_widget(close_btn)

        popup = Popup(
            title='Statistics',
            content=content,
            size_hint=(0.75, 0.65),
            auto_dismiss=False
        )

        close_btn.bind(on_press=popup.dismiss)
        popup.open()

    def show_leaderboard(self, instance):
        content = BoxLayout(orientation='vertical', spacing=5, padding=8)

        title_label = Label(
            text='[b][color=FFD966]LEADERBOARD[/color][/b]',
            markup=True,
            size_hint=(1, 0.08),
            halign='center',
            font_size='13sp'
        )
        content.add_widget(title_label)

        leaderboard = Leaderboard()
        top_scores = leaderboard.get_top_scores()

        scroll = ScrollView(size_hint=(1, 0.8))

        leaderboard_layout = BoxLayout(orientation='vertical', size_hint=(1, None), spacing=3)
        leaderboard_layout.bind(minimum_height=leaderboard_layout.setter('height'))

        header_row = BoxLayout(size_hint=(1, None), height=28, spacing=3)
        headers = ['#', 'NAME', 'SCORE']
        for header in headers:
            lbl = Label(
                text=f'[b]{header}[/b]',
                markup=True,
                size_hint=(1 / 3, 1),
                color=TEXT_GOLD,
                font_size='10sp',
                bold=True
            )
            header_row.add_widget(lbl)
        leaderboard_layout.add_widget(header_row)

        if top_scores:
            for i, entry in enumerate(top_scores[:10], 1):
                row = BoxLayout(size_hint=(1, None), height=26, spacing=3)

                rank_lbl = Label(
                    text=str(i),
                    size_hint=(1 / 3, 1),
                    color=TEXT_GOLD if i <= 3 else TEXT_SECONDARY,
                    font_size='9sp',
                    bold=True if i <= 3 else False
                )
                row.add_widget(rank_lbl)

                name_lbl = Label(
                    text=entry.name[:12],
                    size_hint=(1 / 3, 1),
                    color=TEXT_SECONDARY,
                    font_size='9sp'
                )
                row.add_widget(name_lbl)

                score_lbl = Label(
                    text=str(entry.score),
                    size_hint=(1 / 3, 1),
                    color=TEXT_GOLD,
                    font_size='9sp'
                )
                row.add_widget(score_lbl)

                leaderboard_layout.add_widget(row)
        else:
            empty_label = Label(
                text='No scores yet',
                size_hint=(1, None),
                height=50,
                font_size='10sp',
                color=TEXT_DIM
            )
            leaderboard_layout.add_widget(empty_label)

        scroll.add_widget(leaderboard_layout)
        content.add_widget(scroll)

        close_btn = AnimatedButton(
            text='CLOSE',
            size_hint=(1, 0.1),
            background_color=ACCENT_BLUE,
            font_size='11sp',
            color=TEXT_PRIMARY
        )
        content.add_widget(close_btn)

        popup = Popup(
            title='Leaderboard',
            content=content,
            size_hint=(0.85, 0.7),
            auto_dismiss=False
        )

        close_btn.bind(on_press=popup.dismiss)
        popup.open()


class TicTacToeApp(App):
    def build(self):
        self.title = "Tic-Tac-Toe"

        sm = ScreenManager(transition=FadeTransition())
        sm.add_widget(LoginScreen(name='login'))
        sm.add_widget(MainMenuScreen(name='menu'))
        sm.add_widget(GameScreen(name='game'))

        return sm


if __name__ == '__main__':
    TicTacToeApp().run()