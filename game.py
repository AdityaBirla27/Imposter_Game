import warnings
warnings.filterwarnings("ignore")

import customtkinter as ctk
import google.generativeai as genai
import random
import json
import threading
import sys
import time
import os 
# --- CONFIGURATION ---
API_KEY = "PASTE_YOUR_KEY_HERE"

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class ImposterGame(ctk.CTk):
    def __init__(self):
            super().__init__()

            self.title("Infinite Imposter - Ultimate Edition")
            self.geometry("500x800")
            
            # MAC OS FIX
            self.lift()
            self.attributes('-topmost',True)
            self.after_idle(self.attributes,'-topmost',False)
            
            # Game State
            self.player_names = []
            self.player_data = [] 
            self.saved_settings = {}       
            self.current_index = 0
            self.game_data = {}
            self.processing = False 
            
            # History File Setup
            current_folder = os.path.dirname(os.path.abspath(__file__))
            self.history_file = os.path.join(current_folder, "used_words.txt")
            
            self.used_words = []
            self.load_history()
            self.used_words = []
            self.load_history()

            # GUI Container
            self.container = ctk.CTkFrame(self)
            self.container.pack(fill="both", expand=True, padx=20, pady=20)
            
            self.show_home()

    def load_history(self):
        try:
            # Check the specific Documents path
            if os.path.exists(self.history_file):
                with open(self.history_file, "r") as f:
                    self.used_words = [line.strip() for line in f.readlines() if line.strip()]
                print(f"📚 Loaded {len(self.used_words)} words from: {self.history_file}")
            else:
                self.used_words = []
        except Exception as e:
            print(f"⚠️ Error loading history: {e}")
            self.used_words = []

    def save_to_history(self, word):
        try:
            with open(self.history_file, "a") as f:
                f.write(word + "\n")
            print(f"💾 Saved '{word}' to history.")
        except Exception as e:
            print(f"⚠️ Could not save word: {e}")
    
    def clear_frame(self):
        for widget in self.container.winfo_children():
            widget.destroy()

    # ================= SCENE 1: HOME =================
    def show_home(self):
        self.clear_frame()
        self.processing = False
        
        lbl_title = ctk.CTkLabel(self.container, text="INFINITE\nIMPOSTER", font=("Arial", 40, "bold"), text_color="#3b82f6")
        lbl_title.pack(pady=(60, 10))

        ctk.CTkLabel(self.container, text="AI Powered Party Game", text_color="gray").pack(pady=(0, 40))

        ctk.CTkButton(self.container, text="GET STARTED", height=50, font=("Arial", 18, "bold"), command=self.show_setup).pack(fill="x", pady=10)
        
        self.clear_btn = ctk.CTkButton(
            self.container, 
            text="Clear History", 
            fg_color="#ef4444", 
            hover_color="darkred",
            command=self.clear_history
        )
        self.clear_btn.pack(fill="x", pady=10)

        ctk.CTkButton(self.container, text="How to Play", fg_color="transparent", border_width=2, text_color="gray", command=self.show_rules).pack(fill="x", pady=10)
    
    def clear_history(self):
            try:
                # Wipe the file clean
                with open(self.history_file, "w") as f:
                    f.write("")
                
                # Reset the game memory
                self.used_words = []
                print("🗑️ History deleted successfully.")
                
                # Visual Feedback on the button
                self.clear_btn.configure(text="History Deleted!", fg_color="green")
                
                # Reset button text after 2 seconds
                self.after(2000, lambda: self.clear_btn.configure(text="Clear History", fg_color="#ef4444"))
                
            except Exception as e:
                print(f"⚠️ Error clearing history: {e}")
        
    def show_rules(self):
        self.clear_frame()
        ctk.CTkLabel(self.container, text="How to Play", font=("Arial", 24, "bold")).pack(pady=20)
        rules = [
            "1. Setup: Choose players & imposter count.",
            "2. Chaos Mode: Rare chance for 0 or All imposters.",
            "3. Roles: Crew sees the Secret Word.",
            "4. Imposters: Either see '???' or a Fake Word (Hard Mode).",
            "5. Goal: Describe your word without getting caught."
        ]
        for rule in rules:
            ctk.CTkLabel(self.container, text=rule, wraplength=400, justify="left").pack(pady=8, anchor="w")
        ctk.CTkButton(self.container, text="Back", command=self.show_home).pack(pady=30)

    # ================= SCENE 2: SETUP =================
    def show_setup(self):
        self.clear_frame()
        self.processing = False
        
        header = ctk.CTkFrame(self.container, fg_color="transparent")
        header.pack(fill="x")
        ctk.CTkButton(header, text="←", width=40, command=self.show_home, fg_color="transparent", border_width=1).pack(side="left")
        ctk.CTkLabel(header, text="Game Setup", font=("Arial", 20, "bold")).pack(side="left", padx=80)

        ctk.CTkLabel(self.container, text="Players", font=("Arial", 14, "bold")).pack(pady=(10, 5), anchor="w")
        self.scroll_frame = ctk.CTkScrollableFrame(self.container, height=150)
        self.scroll_frame.pack(fill="x", pady=5)
        
        self.player_entries = []

        def add_player_row(name=""):
            row = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
            row.pack(fill="x", pady=2)
            entry = ctk.CTkEntry(row, placeholder_text="Name")
            if name: entry.insert(0, name)
            entry.pack(side="left", fill="x", expand=True, padx=(0, 5))
            ctk.CTkButton(row, text="×", width=30, fg_color="#ef4444", command=lambda: self.remove_player_row(row, entry)).pack(side="right")
            self.player_entries.append((row, entry))

        if not self.player_names:
            add_player_row("Player 1"); add_player_row("Player 2"); add_player_row("Player 3"); add_player_row("Player 4")
        else:
            for name in self.player_names: add_player_row(name)

        ctk.CTkButton(self.container, text="+ Add Player", fg_color="#334155", command=lambda: add_player_row()).pack(pady=5)

        # Settings
        self.settings_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        self.settings_frame.pack(fill="x", pady=10)
        
        # Chaos Mode
        self.chaos_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(self.settings_frame, text="Chaos Mode (Hidden Count)", variable=self.chaos_var, command=self.toggle_slider).pack(anchor="w", pady=5)
        
        # Hard Mode (Hints)
        self.hint_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(self.settings_frame, text="Hard Mode (Imposter Hints)", variable=self.hint_var).pack(anchor="w", pady=5)

        self.slider_label = ctk.CTkLabel(self.settings_frame, text="Number of Imposters: 1")
        self.slider_label.pack(anchor="w", pady=(5,0))
        self.imposter_slider = ctk.CTkSlider(self.settings_frame, from_=1, to=2, number_of_steps=1, command=self.update_slider_label)
        self.imposter_slider.pack(fill="x", pady=5)

        # Categories
        ctk.CTkLabel(self.container, text="Categories", font=("Arial", 14, "bold")).pack(pady=(5, 5), anchor="w")
        self.cat_vars = {
            "General Knowledge": ctk.BooleanVar(value=True), "Food": ctk.BooleanVar(value=False),
            "Movies": ctk.BooleanVar(value=False), "Places": ctk.BooleanVar(value=False),
            "Animals": ctk.BooleanVar(value=False)
        }
        grid_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        grid_frame.pack(fill="x")
        for i, (label, var) in enumerate(list(self.cat_vars.items())):
            ctk.CTkCheckBox(grid_frame, text=label, variable=var).grid(row=i//2, column=i%2, sticky="w", padx=10, pady=5)

        # Custom Category
        self.custom_cat_var = ctk.StringVar()
        ctk.CTkEntry(self.container, placeholder_text="Mix in custom? (e.g. Anime...)", textvariable=self.custom_cat_var).pack(fill="x", pady=(10,0))
        ctk.CTkLabel(self.container, text="(Will be mixed with selected checkboxes)", font=("Arial", 10), text_color="gray").pack()

        self.start_btn = ctk.CTkButton(self.container, text="START GAME", height=50, font=("Arial", 16, "bold"), command=self.handle_setup_start)
        self.start_btn.pack(side="bottom", fill="x", pady=20)
        self.after(100, self.update_slider_max)

    def remove_player_row(self, row, entry):
        if len(self.player_entries) <= 3: return 
        row.destroy()
        self.player_entries = [p for p in self.player_entries if p[1] != entry]
        self.update_slider_max()

    def update_slider_max(self):
        count = len(self.player_entries)
        max_imp = max(1, count - 1)
        self.imposter_slider.configure(to=max_imp, number_of_steps=max_imp-1)
        self.imposter_slider.set(min(self.imposter_slider.get(), max_imp))
        self.update_slider_label(self.imposter_slider.get())

    def update_slider_label(self, value):
        self.slider_label.configure(text=f"Number of Imposters: {int(value)}")

    def toggle_slider(self):
        if self.chaos_var.get():
            self.imposter_slider.pack_forget()
            self.slider_label.configure(text="Number of Imposters: ???")
        else:
            self.slider_label.pack(anchor="w", pady=(5,0))
            self.imposter_slider.pack(fill="x", pady=5)
            self.update_slider_max()

    # ================= LOGIC =================
    def handle_setup_start(self):
        if self.processing: return 
        self.processing = True
        self.start_btn.configure(state="disabled", text="Loading...")

        try:
            raw_names = [p[1].get().strip() for p in self.player_entries]
            self.player_names = [n for n in raw_names if n != ""]
        except:
            self.show_setup(); return

        if len(self.player_names) < 3:
            self.processing = False
            self.start_btn.configure(state="normal", text="START GAME")
            return
        
        # Save Settings (Including Hints!)
        self.saved_settings = { 
            "chaos": self.chaos_var.get(), 
            "manual_count": int(self.imposter_slider.get()),
            "hints": self.hint_var.get() 
        }
        self.start_new_round(category_override=None)

    def start_new_round(self, category_override=None):
        self.clear_frame()
        
        if category_override:
            final_category = category_override
        else:
            active_pool = [name for name, var in self.cat_vars.items() if var.get()]
            custom_txt = self.custom_cat_var.get().strip()
            if custom_txt:
                custom_items = [c.strip() for c in custom_txt.split(',') if c.strip()]
                active_pool.extend(custom_items)
            
            if not active_pool: active_pool = ["General Knowledge"]
            final_category = random.choice(active_pool)

        self.loader_label = ctk.CTkLabel(self.container, text=f"Category: {final_category}\nGenerating...", font=("Arial", 20))
        self.loader_label.pack(expand=True)
        
        is_chaos = self.saved_settings["chaos"]
        total_players = len(self.player_names)
        
        if is_chaos:
            population = list(range(total_players + 1)) 
            weights = [1 if i==0 or i==total_players else 10 for i in population]
            imposter_count = random.choices(population, weights=weights, k=1)[0]
        else:
            imposter_count = self.saved_settings["manual_count"]
            
        self.config = { "category": final_category, "imposter_count": imposter_count }
        threading.Thread(target=self.call_gemini).start()

    def call_gemini(self):
            try:
                if API_KEY == "PASTE_YOUR_KEY_HERE" or not API_KEY: raise Exception("Missing API Key")

                genai.configure(api_key=API_KEY)
                
                # Randomize Creativity (Temperature) ---
                current_temp = random.uniform(0, 1.5)
                
                # Create the config
                config = genai.types.GenerationConfig(
                    temperature=current_temp
                )
                
                model = genai.GenerativeModel("gemma-3-27b-it") 
                
                forbidden = ", ".join(self.used_words)
                needed_clues = len(self.player_names)
                
                # "Anti-Boring" Prompt
                # We explicitly tell the AI to avoid generic answers.
                prompt = f"""
                You are a backend API for a party game. You only output JSON.
                
                Task: Create a round for the game 'Imposter'.
                Category: "{self.config['category']}".
                Forbidden Previous Words: [{forbidden}].
                
                INSTRUCTIONS:
                1. Pick a 'real_word' from the category.
                2. CRITICAL: Do NOT pick the most obvious/generic words (e.g., if Category is 'Fruit', avoid 'Apple' or 'Banana'). Pick something slightly more specific or interesting.
                3. Create {needed_clues} 'safe_words' (clues) related to the real word.
                
                Format:
                {{
                    "category": "{self.config['category']}",
                    "real_word": "Actual Word",
                    "safe_words": ["Clue1", "Clue2", "Clue3"]
                }}
                
                OUTPUT JSON ONLY. NO MARKDOWN. NO INTRO TEXT.
                """
                
                #  Pass the config to the generator ---
                response = model.generate_content(prompt, generation_config=config)
                text = response.text
                
                start = text.find('{')
                end = text.rfind('}') + 1
                
                if start == -1 or end == 0: 
                    text = text.replace("'", '"')
                    start = text.find('{')
                    end = text.rfind('}') + 1
                    if start == -1: raise Exception("AI did not return valid JSON")
                    
                json_str = text[start:end]
                self.game_data = json.loads(json_str)
                
                if "real_word" not in self.game_data or "safe_words" not in self.game_data:
                    raise Exception("AI missing required fields")

                real_word = self.game_data['real_word']
                
                # Save to history so we don't get it again
                self.used_words.append(real_word)
                self.save_to_history(real_word)
                
                indices = list(range(len(self.player_names)))
                random.shuffle(indices)
                imp_indices = indices[:self.config['imposter_count']]
                
                self.player_data = []
                clues_list = self.game_data['safe_words']
                while len(clues_list) < len(self.player_names): clues_list.append("Vague Hint")

                use_hints = self.saved_settings.get("hints", True)

                for i, name in enumerate(self.player_names):
                    if i in imp_indices:
                        role = "imposter"
                        if use_hints:
                            clue = clues_list.pop(0) 
                        else:
                            clue = "???" 
                    else:
                        role = "crew"
                        clue = real_word
                    self.player_data.append({"name": name, "role": role, "clue": clue})

                self.current_index = 0
                self.after(0, self.show_pass_screen)

            except Exception as e:
                print(f"❌ ERROR: {e}")
                self.after(0, lambda err=str(e): self.show_error_screen(err))      
        
    def show_error_screen(self, error_msg):
        self.clear_frame()
        ctk.CTkLabel(self.container, text="AI GENERATION FAILED", font=("Arial", 24, "bold"), text_color="#ef4444").pack(pady=(40, 10))
        err_box = ctk.CTkTextbox(self.container, height=100); err_box.pack(fill="x", padx=20)
        err_box.insert("0.0", f"Error Details:\n{error_msg}"); err_box.configure(state="disabled")
        ctk.CTkButton(self.container, text="Try Again", height=50, command=lambda: self.start_new_round(None)).pack(fill="x", pady=10)
        ctk.CTkButton(self.container, text="Return to Menu", height=50, fg_color="transparent", border_width=1, command=self.show_setup).pack(fill="x", pady=10)

    # ================= SCENE 3: PASS DEVICE =================
    def show_pass_screen(self):
        self.clear_frame()
        p_data = self.player_data[self.current_index]
        ctk.CTkLabel(self.container, text=f"PLAYER {self.current_index + 1}", fg_color="#3b82f6", text_color="white", corner_radius=10, padx=10, pady=5).pack(pady=40)
        ctk.CTkLabel(self.container, text="Pass device to:", font=("Arial", 16)).pack()
        ctk.CTkLabel(self.container, text=p_data['name'], font=("Arial", 30, "bold"), text_color="#3b82f6").pack(pady=10)
        frame = ctk.CTkFrame(self.container, border_color="gray", border_width=1); frame.pack(pady=20, padx=20, fill="x")
        ctk.CTkLabel(frame, text="🔒 Security Check\nOnly this player should see the screen.").pack(pady=20)
        ctk.CTkButton(self.container, text="Tap to Reveal", height=50, fg_color="#eab308", text_color="black", font=("Arial", 16, "bold"), command=self.show_reveal).pack(fill="x", side="bottom", pady=20)

    # ================= SCENE 4: REVEAL =================
    def show_reveal(self):
        self.clear_frame()
        p_data = self.player_data[self.current_index]
        role = p_data['role']; word = p_data['clue']
        
        if role == "crew":
            color = "#22c55e"; title = "YOU ARE CREW"; sub = "Say a word related to this."
        else:
            color = "#ef4444"; title = "YOU ARE IMPOSTER"
            # DISPLAY FIX: Different text for ??? vs Fake Word
            if word == "???":
                sub = "You don't know the word.\nFake it till you make it!"
            else:
                sub = "⚠️ THIS IS A FAKE WORD.\nUse it to blend in."
        
        ctk.CTkLabel(self.container, text=title, font=("Arial", 24, "bold"), text_color=color).pack(pady=(40, 10))
        card = ctk.CTkFrame(self.container, border_color=color, border_width=2, fg_color="transparent"); card.pack(fill="x", padx=20, pady=20)
        ctk.CTkLabel(card, text=self.game_data['category'], font=("Arial", 12)).pack(pady=(15, 0))
        ctk.CTkLabel(card, text=word, font=("Arial", 32, "bold")).pack(pady=10)
        ctk.CTkLabel(card, text=sub, text_color="gray").pack(pady=(0, 15))
        ctk.CTkButton(self.container, text="Got it! (Hide)", height=50, command=self.next_player).pack(fill="x", side="bottom", pady=20)

    def next_player(self):
        self.current_index += 1
        if self.current_index >= len(self.player_names): self.show_game_on()
        else: self.show_pass_screen()

    # ================= SCENE 5: GAME ON =================
    def show_game_on(self):
        self.clear_frame()
        ctk.CTkLabel(self.container, text="Game On!", font=("Arial", 40, "bold"), text_color="#3b82f6").pack(pady=(50, 20))
        ctk.CTkLabel(self.container, text="The Category is:").pack()
        ctk.CTkLabel(self.container, text=self.game_data['category'], font=("Arial", 24, "bold"), text_color="#eab308").pack(pady=10)
        
        start_player = random.choice(self.player_names)
        box = ctk.CTkFrame(self.container); box.pack(fill="x", padx=20, pady=20)
        ctk.CTkLabel(box, text="Start the Round:", font=("Arial", 14, "bold")).pack(pady=(10, 0))
        ctk.CTkLabel(box, text=start_player, font=("Arial", 20, "bold"), text_color="#3b82f6").pack(pady=(5, 5))
        
        ctk.CTkButton(self.container, text="End Round & Reveal", height=50, fg_color="transparent", border_width=2, border_color="gray", command=self.show_end_screen).pack(fill="x", side="bottom", pady=20)

    # ================= SCENE 6: END SCREEN =================
    def show_end_screen(self):
        self.clear_frame()
        ctk.CTkLabel(self.container, text="Round Over", font=("Arial", 30, "bold")).pack(pady=20)
        
        r_frame = ctk.CTkFrame(self.container, border_color="#22c55e", border_width=2); r_frame.pack(fill="x", pady=5)
        ctk.CTkLabel(r_frame, text="REAL WORD", text_color="#22c55e", font=("Arial", 10)).pack(pady=(5,0))
        ctk.CTkLabel(r_frame, text=self.game_data['real_word'], font=("Arial", 20, "bold")).pack(pady=(0,5))

        ctk.CTkLabel(self.container, text="THE IMPOSTERS:", font=("Arial", 14, "bold"), text_color="#ef4444").pack(pady=(20, 5))
        scroll = ctk.CTkScrollableFrame(self.container, height=200, fg_color="transparent"); scroll.pack(fill="x")

        found = False
        for p in self.player_data:
            if p['role'] == "imposter":
                found = True
                row = ctk.CTkFrame(scroll, fg_color="#331111"); row.pack(fill="x", pady=2)
                ctk.CTkLabel(row, text=f"{p['name']}", font=("Arial", 16, "bold"), width=100, anchor="w").pack(side="left", padx=10)
                ctk.CTkLabel(row, text=f"Clue: {p['clue']}", text_color="gray").pack(side="right", padx=10)

        if not found: ctk.CTkLabel(scroll, text="NO IMPOSTERS! (Chaos Mode)", font=("Arial", 16)).pack(pady=10)

        ctk.CTkButton(self.container, text="Play Again", height=40, command=lambda: self.start_new_round(None)).pack(fill="x", pady=5)
        ctk.CTkButton(self.container, text="Settings", height=40, fg_color="transparent", border_width=1, command=self.show_home).pack(fill="x", pady=5)

if __name__ == "__main__":
    app = ImposterGame()
    app.mainloop()