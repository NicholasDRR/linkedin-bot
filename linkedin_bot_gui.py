import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
import queue
import logging
from datetime import datetime
import sys
import os
import json
import base64

# Import the bot functionality
from linkedin_bot_core import LinkedInBot

class LinkedInBotGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("LinkedIn Auto Connector Bot")
        self.root.geometry("800x600")
        self.root.resizable(True, True)
        
        # Queue for thread-safe log updates
        self.log_queue = queue.Queue()
        
        # Bot instance
        self.bot = None
        self.bot_thread = None
        self.is_running = False
        
        # Credentials file path
        self.credentials_file = "linkedin_credentials.json"
        
        # Setup GUI
        self.setup_gui()
        self.setup_logging()
        
        # Load saved credentials
        self.load_credentials()
        
        # Start log update checker
        self.check_log_queue()
    
    def setup_gui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="LinkedIn Auto Connector Bot", 
                               font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Input fields
        ttk.Label(main_frame, text="Email/Usuário:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.username_entry = ttk.Entry(main_frame, width=40)
        self.username_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Label(main_frame, text="Senha:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.password_entry = ttk.Entry(main_frame, width=40, show="*")
        self.password_entry.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Label(main_frame, text="Chave de Busca:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.search_key_entry = ttk.Entry(main_frame, width=40)
        self.search_key_entry.grid(row=3, column=1, sticky=(tk.W, tk.E), pady=5)
        self.search_key_entry.insert(0, "tech recruiter")  # Default value
        
        # Max connections
        ttk.Label(main_frame, text="Max Conexões:").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.max_connections_var = tk.StringVar(value="80")
        self.max_connections_entry = ttk.Entry(main_frame, width=40, textvariable=self.max_connections_var)
        self.max_connections_entry.grid(row=4, column=1, sticky=(tk.W, tk.E), pady=5)
        
        # Remember credentials checkbox
        self.remember_credentials_var = tk.BooleanVar()
        self.remember_checkbox = ttk.Checkbutton(main_frame, text="🔐 Lembrar credenciais", 
                                                 variable=self.remember_credentials_var)
        self.remember_checkbox.grid(row=5, column=0, columnspan=2, sticky=tk.W, pady=5)
        
        # Buttons frame
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=6, column=0, columnspan=2, pady=20)
        
        self.start_button = ttk.Button(button_frame, text="Iniciar Bot", 
                                      command=self.start_bot, style="Success.TButton")
        self.start_button.pack(side=tk.LEFT, padx=5)
        
        self.stop_button = ttk.Button(button_frame, text="Parar Bot", 
                                     command=self.stop_bot, state=tk.DISABLED, style="Danger.TButton")
        self.stop_button.pack(side=tk.LEFT, padx=5)
        
        self.clear_button = ttk.Button(button_frame, text="Limpar Logs", 
                                      command=self.clear_logs)
        self.clear_button.pack(side=tk.LEFT, padx=5)
        
        self.clear_creds_button = ttk.Button(button_frame, text="🗑️ Limpar Credenciais", 
                                            command=self.clear_saved_credentials)
        self.clear_creds_button.pack(side=tk.LEFT, padx=5)
        
        # Progress bar
        self.progress_var = tk.StringVar(value="Pronto para iniciar")
        ttk.Label(main_frame, text="Status:").grid(row=7, column=0, sticky=tk.W, pady=5)
        self.status_label = ttk.Label(main_frame, textvariable=self.progress_var)
        self.status_label.grid(row=7, column=1, sticky=tk.W, pady=5)
        
        # Progress bar
        self.progress_bar = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress_bar.grid(row=8, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        
        # Logs frame
        logs_frame = ttk.LabelFrame(main_frame, text="Logs", padding="10")
        logs_frame.grid(row=9, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        logs_frame.columnconfigure(0, weight=1)
        logs_frame.rowconfigure(0, weight=1)
        main_frame.rowconfigure(9, weight=1)
        
        # Log text area
        self.log_text = scrolledtext.ScrolledText(logs_frame, height=15, width=80)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure text tags for colored logs
        self.log_text.tag_configure("INFO", foreground="blue")
        self.log_text.tag_configure("ERROR", foreground="red")
        self.log_text.tag_configure("WARNING", foreground="orange")
        self.log_text.tag_configure("SUCCESS", foreground="green")
        
    def setup_logging(self):
        # Create custom handler for GUI
        class GUILogHandler(logging.Handler):
            def __init__(self, log_queue):
                super().__init__()
                self.log_queue = log_queue
            
            def emit(self, record):
                log_entry = self.format(record)
                self.log_queue.put((record.levelname, log_entry))
        
        # Setup logging
        self.gui_handler = GUILogHandler(self.log_queue)
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        self.gui_handler.setFormatter(formatter)
        
        # Get root logger and add our handler
        root_logger = logging.getLogger()
        root_logger.addHandler(self.gui_handler)
        root_logger.setLevel(logging.INFO)
    
    def check_log_queue(self):
        """Check for new log messages and update the text widget"""
        try:
            while True:
                level, message = self.log_queue.get_nowait()
                self.add_log_message(level, message)
        except queue.Empty:
            pass
        
        # Schedule next check
        self.root.after(100, self.check_log_queue)
    
    def add_log_message(self, level, message):
        """Add a log message to the text widget"""
        self.log_text.insert(tk.END, f"{message}\n", level)
        self.log_text.see(tk.END)
    
    def validate_inputs(self):
        """Validate user inputs"""
        if not self.username_entry.get().strip():
            messagebox.showerror("Erro", "Por favor, insira o email/usuário")
            return False
        
        if not self.password_entry.get().strip():
            messagebox.showerror("Erro", "Por favor, insira a senha")
            return False
        
        if not self.search_key_entry.get().strip():
            messagebox.showerror("Erro", "Por favor, insira a chave de busca")
            return False
        
        try:
            max_conn = int(self.max_connections_var.get())
            if max_conn <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Erro", "Por favor, insira um número válido para max conexões")
            return False
        
        return True
    
    def start_bot(self):
        """Start the bot in a separate thread"""
        if not self.validate_inputs():
            return
        
        if self.is_running:
            messagebox.showwarning("Aviso", "O bot já está em execução")
            return
        
        # Update UI
        self.is_running = True
        self.start_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        self.progress_var.set("Iniciando bot...")
        self.progress_bar.start()
        
        # Clear previous logs
        self.clear_logs()
        
        # Get values
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        search_key = self.search_key_entry.get().strip()
        max_connections = int(self.max_connections_var.get())
        
        # Save credentials if requested
        self.save_credentials(username, password)
        
        # Create and start bot thread
        self.bot = LinkedInBot(username, password, search_key, max_connections)
        self.bot_thread = threading.Thread(target=self.run_bot, daemon=True)
        self.bot_thread.start()
        
        logging.info("Bot iniciado com sucesso!")
    
    def run_bot(self):
        """Run the bot (called in separate thread)"""
        try:
            self.bot.run()
        except Exception as e:
            logging.error(f"Erro durante execução do bot: {e}")
        finally:
            # Update UI in main thread
            self.root.after(0, self.bot_finished)
    
    def bot_finished(self):
        """Called when bot finishes (runs in main thread)"""
        self.is_running = False
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.progress_var.set("Bot finalizado")
        self.progress_bar.stop()
        logging.info("Bot finalizado!")
    
    def stop_bot(self):
        """Stop the bot"""
        if self.bot:
            self.bot.stop()
        self.bot_finished()
        logging.info("Bot parado pelo usuário")
    
    def clear_logs(self):
        """Clear the log text area"""
        self.log_text.delete(1.0, tk.END)
    
    def encode_credentials(self, username, password):
        """Encode credentials for storage"""
        try:
            credentials = {
                "username": base64.b64encode(username.encode()).decode(),
                "password": base64.b64encode(password.encode()).decode()
            }
            return credentials
        except Exception as e:
            logging.error(f"Erro ao codificar credenciais: {e}")
            return None
    
    def decode_credentials(self, credentials):
        """Decode credentials from storage"""
        try:
            username = base64.b64decode(credentials["username"]).decode()
            password = base64.b64decode(credentials["password"]).decode()
            return username, password
        except Exception as e:
            logging.error(f"Erro ao decodificar credenciais: {e}")
            return None, None
    
    def save_credentials(self, username, password):
        """Save credentials to file"""
        try:
            if not self.remember_credentials_var.get():
                # If remember is not checked, remove existing credentials
                if os.path.exists(self.credentials_file):
                    os.remove(self.credentials_file)
                return
            
            encoded_creds = self.encode_credentials(username, password)
            if encoded_creds:
                with open(self.credentials_file, 'w') as f:
                    json.dump(encoded_creds, f)
                logging.info("✅ Credenciais salvas com sucesso")
        except Exception as e:
            logging.error(f"Erro ao salvar credenciais: {e}")
    
    def load_credentials(self):
        """Load credentials from file"""
        try:
            if os.path.exists(self.credentials_file):
                with open(self.credentials_file, 'r') as f:
                    encoded_creds = json.load(f)
                
                username, password = self.decode_credentials(encoded_creds)
                if username and password:
                    self.username_entry.insert(0, username)
                    self.password_entry.insert(0, password)
                    self.remember_credentials_var.set(True)
                    logging.info("✅ Credenciais carregadas automaticamente")
        except Exception as e:
            logging.error(f"Erro ao carregar credenciais: {e}")
    
    def clear_credentials(self):
        """Clear saved credentials"""
        try:
            if os.path.exists(self.credentials_file):
                os.remove(self.credentials_file)
                logging.info("✅ Credenciais removidas")
        except Exception as e:
            logging.error(f"Erro ao remover credenciais: {e}")
    
    def clear_saved_credentials(self):
        """Clear saved credentials and form fields"""
        try:
            # Ask for confirmation
            if messagebox.askyesno("Confirmar", "Deseja limpar as credenciais salvas?"):
                # Clear file
                self.clear_credentials()
                
                # Clear form fields
                self.username_entry.delete(0, tk.END)
                self.password_entry.delete(0, tk.END)
                self.remember_credentials_var.set(False)
                
                messagebox.showinfo("Sucesso", "Credenciais removidas com sucesso!")
        except Exception as e:
            logging.error(f"Erro ao limpar credenciais: {e}")
            messagebox.showerror("Erro", f"Erro ao limpar credenciais: {e}")

def main():
    root = tk.Tk()
    app = LinkedInBotGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main() 