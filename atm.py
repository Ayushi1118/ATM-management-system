import tkinter as tk
from tkinter import messagebox, simpledialog, scrolledtext
from datetime import datetime
import json

# --- Constants ---
MAX_ACCOUNTS = 100
ACCOUNTS_FILE = "accounts.json"
ADMIN_USERNAME = "raj"
ADMIN_PASSWORD = "raj123"

# --- Data Structures ---
class Transaction:
    """Represents a single transaction in the account history."""
    def __init__(self, type, amount, timestamp):
        self.type = type
        self.amount = amount
        self.timestamp = timestamp
        self.next = None

class Account:
    """Represents an ATM account."""
    def __init__(self, accountNumber, name, pin, balance, history=None):
        self.accountNumber = accountNumber
        self.name = name
        self.pin = pin
        self.balance = balance
        self.history = history

# --- JSON Serialization/Deserialization Helpers ---
def transaction_to_dict(transaction):
    if transaction:
        data = {
            "type": transaction.type,
            "amount": transaction.amount,
            "timestamp": transaction.timestamp.isoformat(),
            "next": transaction_to_dict(transaction.next)
        }
        if hasattr(transaction, "recipient_account_number"):
            data["recipient_account_number"] = transaction.recipient_account_number
        return data
    return None

def dict_to_transaction(data):
    if data:
        try:
            timestamp_obj = datetime.fromisoformat(data["timestamp"])
        except ValueError:
            timestamp_obj = datetime.now()
        transaction = Transaction(data["type"], data["amount"], timestamp_obj)
        transaction.next = dict_to_transaction(data["next"])
        if "recipient_account_number" in data:
            transaction.recipient_account_number = data["recipient_account_number"]
        return transaction
    return None

def account_to_dict(account):
    return {
        "accountNumber": account.accountNumber,
        "name": account.name,
        "pin": account.pin,
        "balance": account.balance,
        "history": transaction_to_dict(account.history)
    }

def dict_to_account(data):
    try:
        history_data_list = []
        current_data = data.get("history")
        while current_data:
            history_data_list.append(current_data)
            current_data = current_data.get("next")
        reconstructed_history = None
        for i in range(len(history_data_list) - 1, -1, -1):
            item = history_data_list[i]
            try:
                timestamp_obj = datetime.fromisoformat(item["timestamp"])
            except ValueError:
                timestamp_obj = datetime.now()
            new_node = Transaction(item["type"], item["amount"], timestamp_obj)
            # Restore recipient_account_number if present
            if "recipient_account_number" in item:
                new_node.recipient_account_number = item["recipient_account_number"]
            new_node.next = reconstructed_history
            reconstructed_history = new_node
        return Account(
            data["accountNumber"],
            data["name"],
            data["pin"],
            data["balance"],
            reconstructed_history
        )
    except KeyError as e:
        messagebox.showerror("Data Error", f"Missing key in account data: {e}. Data: {data}")
        raise
    
# --- Global Account Management ---
accounts = []
logged_in_account_index = -1

def load_accounts():
    global accounts
    try:
        with open(ACCOUNTS_FILE, 'r') as f:
            data = json.load(f)
            accounts = [dict_to_account(acc_data) for acc_data in data]
    except FileNotFoundError:
        accounts = []
    except json.JSONDecodeError:
        messagebox.showerror("Error", "Error loading account data. Starting with an empty database.")
        accounts = []
    except KeyError as e:
        messagebox.showerror("Error", f"Error loading account data: {e}")
        accounts = []

def save_accounts():
    data = [account_to_dict(acc) for acc in accounts]
    try:
        with open(ACCOUNTS_FILE, 'w') as f:
            json.dump(data, f, indent=4)
        messagebox.showinfo("Save Info", "Account data saved successfully.")
    except IOError:
        messagebox.showerror("Error", "Error saving account data.")
    except Exception as e:
        messagebox.showerror("Error", f"An unexpected error occurred while saving accounts: {e}")

def find_account(account_number):
    """Finds an account by its number and returns its index, or -1 if not found."""
    for i, acc in enumerate(accounts):
        if acc.accountNumber == account_number:
            return i
    return -1

def add_transaction(account, type, amount, recipient_account_number=None):
    # Add recipient_account_number as an optional field for transfer transactions
    new_transaction = Transaction(type, amount, datetime.now())
    new_transaction.next = account.history
    # Attach recipient account number if it's a transfer
    if recipient_account_number is not None:
        new_transaction.recipient_account_number = recipient_account_number
    account.history = new_transaction

# --- Tkinter GUI Root Window Setup ---
root = tk.Tk()
root.title("ATM Banking System")
root.geometry("800x600")
root.minsize(800, 400)
root.resizable(False, False)

# --- Gradient Drawing Functions ---
def hex_to_rgb(hex_color):
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

def rgb_to_hex(rgb_tuple):
    return f'#{rgb_tuple[0]:02x}{rgb_tuple[1]:02x}{rgb_tuple[2]:02x}'

def interpolate_color(color1_hex, color2_hex, ratio):
    r1, g1, b1 = hex_to_rgb(color1_hex)
    r2, g2, b2 = hex_to_rgb(color2_hex)
    r = int(r1 + (r2 - r1) * ratio)
    g = int(g1 + (g2 - g1) * ratio)
    b = int(b1 + (b2 - b1) * ratio)
    return rgb_to_hex((r, g, b))

def draw_gradient_background(window, color1, color2):
    canvas = tk.Canvas(window, highlightthickness=0)
    canvas.place(x=0, y=0, relwidth=1, relheight=1)
    window.update_idletasks()
    window_width = window.winfo_width()
    window_height = window.winfo_height()
    num_steps = 256
    for i in range(num_steps):
        ratio = i / (num_steps - 1)
        current_color = interpolate_color(color1, color2, ratio)
        canvas.create_line(0, i * window_height / num_steps,
                           window_width, i * window_height / num_steps,
                           fill=current_color, width=2)
    return canvas

def clear_root_widgets():
    for widget in root.winfo_children():
        widget.destroy()

from PIL import Image, ImageTk

def show_main_menu():
    clear_root_widgets()
    
    # Draw background
    background_container = draw_gradient_background(root, "#89CFF0", "#ADD8E6")

    # Main content frame
    content_frame = tk.Frame(background_container, bg="white", bd=2, relief="groove")
    content_frame.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.8, relheight=0.9)

    # Load and show image (logo.png)
    try:
        image = Image.open("logo.png")  # Ensure this exists in same dir or use absolute path
        image = image.resize((200, 200))
        photo = ImageTk.PhotoImage(image)
        content_frame.image = photo  # Keep reference
        tk.Label(content_frame, image=photo, bg="white").pack(pady=(20, 10))
    except Exception as e:
        print("Could not load image:", e)
    
    # Welcome text
    tk.Label(
        content_frame,
        text="Welcome to the ATM Banking System!",
        font=("Arial", 16, "bold"),
        bg="white",
        fg="#333"
    ).pack(pady=10)

    # Menu buttons
    buttons = [
        ("User Login", login_window, "#4CAF50"),
        ("Create New User Account", create_account_window, "#2196F3"),
        ("Admin Login", admin_login_window, "#FF9800"),
        ("Exit", on_closing, "#F44336")
    ]

    for text, cmd, color in buttons:
        tk.Button(
            content_frame,
            text=text,
            command=cmd,
            width=25,
            height=2,
            bg=color,
            fg="white",
            font=("Arial", 10, "bold")
        ).pack(pady=10)


# --- User Panel Functions ---

def login_window():
    login_win = tk.Toplevel(root)
    login_win.title("User Login")
    login_win.geometry("400x250")
    login_win.transient(root)
    login_win.grab_set()
    login_win.protocol("WM_DELETE_WINDOW", login_win.destroy)
    background_container = draw_gradient_background(login_win, "#A7D9B4", "#C8E6C9")
    content_frame = tk.Frame(background_container, bg="white", bd=2, relief="groove")
    content_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER, relwidth=0.8, relheight=0.8)
    tk.Label(content_frame, text="Account Number:", bg="white").pack(pady=5)
    account_number_entry = tk.Entry(content_frame)
    account_number_entry.pack(pady=5)
    tk.Label(content_frame, text="PIN:", bg="white").pack(pady=5)
    pin_entry = tk.Entry(content_frame, show="*")
    pin_entry.pack(pady=5)

    def attempt_login():
        nonlocal login_win
        try:
            account_number = int(account_number_entry.get())
            pin = int(pin_entry.get())
            index = find_account(account_number)
            if index != -1:
                if accounts[index].pin == pin:
                    global logged_in_account_index
                    logged_in_account_index = index
                    messagebox.showinfo("Success", f"Logged in as account {accounts[index].name}.")
                    login_win.destroy()
                    show_user_menu_on_root()
                else:
                    messagebox.showerror("Error", "Incorrect PIN.")
            else:
                messagebox.showerror("Error", "Account not found.")
        except ValueError:
            messagebox.showerror("Error", "Invalid input. Please enter numbers for account number and PIN.")

    tk.Button(content_frame, text="Login", command=attempt_login, bg="#4CAF50", fg="white").pack(pady=10)

def show_user_menu_on_root():
    global logged_in_account_index
    clear_root_widgets()
    root.title(f"User Account Menu: {accounts[logged_in_account_index].name}")
    root.geometry("450x550")
    background_container = draw_gradient_background(root, "#FFD700", "#FFA500")
    content_frame = tk.Frame(background_container, bg="white", bd=2, relief="groove")
    content_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER, relwidth=0.8, relheight=0.9)
    tk.Label(content_frame, text=f"Welcome, {accounts[logged_in_account_index].name}!", font=("Arial", 14, "bold"), bg="white").pack(pady=10)
    # current_balance_text = tk.StringVar()
    # current_balance_text.set(f"Current Balance: Rs.{accounts[logged_in_account_index].balance:.2f}")
    # tk.Label(content_frame, textvariable=current_balance_text, font=("Arial", 12), bg="white").pack(pady=5)

    def update_balance_label():
        pass # current_balance_text.set(f"Current Balance: Rs.{accounts[logged_in_account_index].balance:.2f}")

    tk.Button(content_frame, text="Deposit", command=lambda: deposit_window(update_balance_label), width=30, height=2, bg="#2196F3", fg="white").pack(pady=5)
    tk.Button(content_frame, text="Withdraw", command=lambda: withdraw_window(update_balance_label), width=30, height=2, bg="#F44336", fg="white").pack(pady=5)
    tk.Button(content_frame, text="Transfer Funds", command=lambda: transfer_window(update_balance_label), width=30, height=2, bg="#FFC107", fg="black").pack(pady=5)
    tk.Button(content_frame, text="Check Balance", command=lambda: messagebox.showinfo("Balance", f"Your current balance is: Rs.{accounts[logged_in_account_index].balance:.2f}"), width=30, height=2, bg="#009688", fg="white").pack(pady=5)
    tk.Button(content_frame, text="Display Account Details", command=display_details_window, width=30, height=2, bg="#607D8B", fg="white").pack(pady=5)
    tk.Button(content_frame, text="Display Transaction History", command=display_history_window, width=30, height=2, bg="#9C27B0", fg="white").pack(pady=5)
    tk.Button(content_frame, text="Logout", command=logout, width=30, height=2, bg="#795548", fg="white").pack(pady=15)

def logout():
    global logged_in_account_index
    logged_in_account_index = -1
    messagebox.showinfo("Info", "Logged out successfully.")
    show_main_menu()

def create_account_window():
    create_win = tk.Toplevel(root)
    create_win.title("Create New Account")
    create_win.geometry("400x350")
    create_win.transient(root)
    create_win.grab_set()
    create_win.protocol("WM_DELETE_WINDOW", create_win.destroy)
    background_container = draw_gradient_background(create_win, "#D8BFD8", "#E6E6FA")
    content_frame = tk.Frame(background_container, bg="white", bd=2, relief="groove")
    content_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER, relwidth=0.8, relheight=0.9)
    tk.Label(content_frame, text="Account Number:", bg="white").pack(pady=2)
    account_number_entry = tk.Entry(content_frame)
    account_number_entry.pack(pady=2)
    tk.Label(content_frame, text="Account Holder Name:", bg="white").pack(pady=2)
    name_entry = tk.Entry(content_frame)
    name_entry.pack(pady=2)
    tk.Label(content_frame, text="PIN (4 digits):", bg="white").pack(pady=2)
    pin_entry = tk.Entry(content_frame, show="*")
    pin_entry.pack(pady=2)
    tk.Label(content_frame, text="Initial Balance:", bg="white").pack(pady=2)
    balance_entry = tk.Entry(content_frame)
    balance_entry.pack(pady=2)

    def create_account_action():
        nonlocal create_win
        try:
            account_number = int(account_number_entry.get())
            name = name_entry.get()
            pin = int(pin_entry.get())
            balance = float(balance_entry.get())
            if len(accounts) >= MAX_ACCOUNTS:
                messagebox.showerror("Error", "Maximum number of accounts reached.")
                return
            if not (1000 <= pin <= 9999):
                messagebox.showerror("Error", "Invalid PIN. Please enter a 4-digit PIN.")
                return
            if balance < 0:
                messagebox.showerror("Error", "Invalid balance. Balance cannot be negative.")
                return
            if find_account(account_number) != -1:
                messagebox.showerror("Error", "Account number already exists. Please choose another.")
                return
            if not name.strip():
                messagebox.showerror("Error", "Account holder name cannot be empty.")
                return
            new_account = Account(account_number, name, pin, balance)
            accounts.append(new_account)
            save_accounts()
            messagebox.showinfo("Success", f"Account {account_number} created successfully!")
            create_win.destroy()
        except ValueError:
            messagebox.showerror("Error", "Invalid input. Please ensure all fields are correctly filled.")
        except Exception as e:
            messagebox.showerror("Error", f"An unexpected error occurred: {e}")

    tk.Button(content_frame, text="Create Account", command=create_account_action, bg="#2196F3", fg="white").pack(pady=10)

def deposit_window(update_balance_cb):
    deposit_win = tk.Toplevel(root)
    deposit_win.title("Deposit Funds")
    deposit_win.geometry("350x200")
    deposit_win.transient(root)
    deposit_win.grab_set()
    deposit_win.protocol("WM_DELETE_WINDOW", deposit_win.destroy)
    content_frame = tk.Frame(deposit_win, bg="#E0F2F7", bd=2, relief="groove")
    content_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER, relwidth=0.9, relheight=0.9)
    tk.Label(content_frame, text="Amount to Deposit:", bg="#E0F2F7").pack(pady=5)
    amount_entry = tk.Entry(content_frame)
    amount_entry.pack(pady=5)

    def perform_deposit():
        nonlocal deposit_win
        try:
            amount = float(amount_entry.get())
            if amount <= 0:
                messagebox.showerror("Error", "Deposit amount must be positive.")
                return
            accounts[logged_in_account_index].balance += amount
            add_transaction(accounts[logged_in_account_index], "DEPOSIT", amount)
            save_accounts()
            messagebox.showinfo("Success", f"Deposited Rs.{amount:.2f}. New balance: Rs.{accounts[logged_in_account_index].balance:.2f}")
            update_balance_cb()
            deposit_win.destroy()
        except ValueError:
            messagebox.showerror("Error", "Invalid amount. Please enter a number.")

    tk.Button(content_frame, text="Deposit", command=perform_deposit, bg="#2196F3", fg="white").pack(pady=10)

def withdraw_window(update_balance_cb):
    withdraw_win = tk.Toplevel(root)
    withdraw_win.title("Withdraw Funds")
    withdraw_win.geometry("350x200")
    withdraw_win.transient(root)
    withdraw_win.grab_set()
    withdraw_win.protocol("WM_DELETE_WINDOW", withdraw_win.destroy)
    content_frame = tk.Frame(withdraw_win, bg="#FCE4EC", bd=2, relief="groove")
    content_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER, relwidth=0.9, relheight=0.9)
    tk.Label(content_frame, text="Amount to Withdraw:", bg="#FCE4EC").pack(pady=5)
    amount_entry = tk.Entry(content_frame)
    amount_entry.pack(pady=5)

    def perform_withdraw():
        nonlocal withdraw_win
        try:
            amount = float(amount_entry.get())
            if amount <= 0:
                messagebox.showerror("Error", "Withdrawal amount must be positive.")
                return
            if amount > accounts[logged_in_account_index].balance:
                messagebox.showerror("Error", "Insufficient funds.")
                return
            accounts[logged_in_account_index].balance -= amount
            add_transaction(accounts[logged_in_account_index], "WITHDRAW", amount)
            save_accounts()
            messagebox.showinfo("Success", f"Withdrew Rs.{amount:.2f}. New balance: Rs.{accounts[logged_in_account_index].balance:.2f}")
            update_balance_cb()
            withdraw_win.destroy()
        except ValueError:
            messagebox.showerror("Error", "Invalid amount. Please enter a number.")

    tk.Button(content_frame, text="Withdraw", command=perform_withdraw, bg="#F44336", fg="white").pack(pady=10)

# In transfer_window, pass recipient_account_number to add_transaction
def transfer_window(update_balance_cb):
    transfer_win = tk.Toplevel(root)
    transfer_win.title("Transfer Funds")
    transfer_win.geometry("400x250")
    transfer_win.transient(root)
    transfer_win.grab_set()
    transfer_win.protocol("WM_DELETE_WINDOW", transfer_win.destroy)
    content_frame = tk.Frame(transfer_win, bg="#FFFDE7", bd=2, relief="groove")
    content_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER, relwidth=0.9, relheight=0.9)
    tk.Label(content_frame, text="Recipient Account Number:", bg="#FFFDE7").pack(pady=5)
    recipient_acc_entry = tk.Entry(content_frame)
    recipient_acc_entry.pack(pady=5)
    tk.Label(content_frame, text="Amount to Transfer:", bg="#FFFDE7").pack(pady=5)
    amount_entry = tk.Entry(content_frame)
    amount_entry.pack(pady=5)
    
    
    def perform_transfer():
        nonlocal transfer_win
        try:
            recipient_acc_num = int(recipient_acc_entry.get())
            amount = float(amount_entry.get())
            recipient_index = find_account(recipient_acc_num)
            if recipient_index == -1:
                messagebox.showerror("Error", "Recipient account not found.")
                return
            if logged_in_account_index == recipient_index:
                messagebox.showerror("Error", "Cannot transfer to the same account.")
                return
            if amount <= 0:
                messagebox.showerror("Error", "Transfer amount must be positive.")
                return
            if amount > accounts[logged_in_account_index].balance:
                messagebox.showerror("Error", "Insufficient funds for transfer.")
                return
            accounts[logged_in_account_index].balance -= amount
            accounts[recipient_index].balance += amount
            add_transaction(accounts[logged_in_account_index], "TRANSFER_OUT", amount, recipient_acc_num)
            add_transaction(accounts[recipient_index], "TRANSFER_IN", amount, accounts[logged_in_account_index].accountNumber)
            save_accounts()
            messagebox.showinfo("Success", f"Transferred Rs.{amount:.2f} to account {recipient_acc_num}. New balance: Rs.{accounts[logged_in_account_index].balance:.2f}")
            update_balance_cb()
            transfer_win.destroy()
        except ValueError:
            messagebox.showerror("Error", "Invalid input. Please ensure numbers are entered correctly.")

    tk.Button(content_frame, text="Perform Transfer", command=perform_transfer, bg="#FFC107", fg="black").pack(pady=10)


def display_details_window():
    if logged_in_account_index == -1:
        messagebox.showerror("Error", "Please log in first.")
        return
    account = accounts[logged_in_account_index]
    details_str = f"Account Number: {account.accountNumber}\n" \
                  f"Name: {account.name}\n" \
                  f"Balance: Rs.{account.balance:.2f}"
    messagebox.showinfo("Account Details", details_str)

def display_history_window():
    if logged_in_account_index == -1:
        messagebox.showerror("Error", "Please log in first.")
        return
    history_win = tk.Toplevel(root)
    history_win.title("Transaction History")
    history_win.geometry("600x500")
    history_win.transient(root)
    history_win.grab_set()
    history_win.protocol("WM_DELETE_WINDOW", history_win.destroy)
    content_frame = tk.Frame(history_win, bg="#E8F5E9", bd=2, relief="groove")
    content_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER, relwidth=0.95, relheight=0.95)
    history_text_area = scrolledtext.ScrolledText(content_frame, wrap=tk.WORD, width=80, height=30)
    history_text_area.pack(padx=5, pady=5)
    history_text_area.config(state=tk.DISABLED)
    history_text_area.config(state=tk.NORMAL)
    history_text_area.delete(1.0, tk.END)
    account = accounts[logged_in_account_index]
    history_text_area.insert(tk.END, f"--- Transaction History for Account {account.accountNumber} ---\n\n")
    current = account.history
    if current is None:
        history_text_area.insert(tk.END, "No transactions recorded for this account.\n")
    else:
        temp_list = []
        while current:
            temp_list.append(current)
            current = current.next
        for transaction in reversed(temp_list):
            timestamp_str = transaction.timestamp.strftime("%Y-%m-%d %H:%M:%S")
            if transaction.type == "TRANSFER_OUT" and hasattr(transaction, "recipient_account_number"):
                history_text_area.insert(
                    tk.END,
                    f"{transaction.type:<12}: Rs.{transaction.amount:10.2f} to Acc:{transaction.recipient_account_number} on {timestamp_str}\n"
                )
            elif transaction.type == "TRANSFER_IN" and hasattr(transaction, "recipient_account_number"):
                history_text_area.insert(
                    tk.END,
                    f"{transaction.type:<12}: Rs.{transaction.amount:10.2f} from Acc:{transaction.recipient_account_number} on {timestamp_str} \n"
                )
            else:
                history_text_area.insert(
                    tk.END,
                    f"{transaction.type:<12}: Rs.{transaction.amount:10.2f} on {timestamp_str}\n"
                )
    history_text_area.config(state=tk.DISABLED)

# --- Admin Panel Functions ---

def admin_login_window():
    admin_login_win = tk.Toplevel(root)
    admin_login_win.title("Admin Login")
    admin_login_win.geometry("400x250")
    admin_login_win.transient(root)
    admin_login_win.grab_set()
    admin_login_win.protocol("WM_DELETE_WINDOW", admin_login_win.destroy)
    background_container = draw_gradient_background(admin_login_win, "#B0C4DE", "#D8BFD8")
    content_frame = tk.Frame(background_container, bg="white", bd=2, relief="groove")
    content_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER, relwidth=0.8, relheight=0.8)
    tk.Label(content_frame, text="Admin Username:", bg="white").pack(pady=5)
    username_entry = tk.Entry(content_frame)
    username_entry.pack(pady=5)
    tk.Label(content_frame, text="Admin Password:", bg="white").pack(pady=5)
    password_entry = tk.Entry(content_frame, show="*")
    password_entry.pack(pady=5)

    def attempt_admin_login():
        nonlocal admin_login_win
        username = username_entry.get()
        password = password_entry.get()
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            messagebox.showinfo("Success", "Admin login successful!")
            admin_login_win.destroy()
            show_admin_panel_on_root()
        else:
            messagebox.showerror("Error", "Invalid admin credentials.")

    tk.Button(content_frame, text="Login", command=attempt_admin_login, bg="#FF9800", fg="white").pack(pady=10)

def show_admin_panel_on_root():
    clear_root_widgets()
    root.title("Admin Panel")
    root.geometry("450x550")
    background_container = draw_gradient_background(root, "#4682B4", "#B0C4DE")
    content_frame = tk.Frame(background_container, bg="white", bd=2, relief="groove")
    content_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER, relwidth=0.8, relheight=0.9)
    tk.Label(content_frame, text="Admin Operations", font=("Arial", 14, "bold"), bg="white").pack(pady=10)
    tk.Button(content_frame, text="View All User Accounts", command=view_all_accounts_admin, width=30, height=2, bg="#4CAF50", fg="white").pack(pady=5)
    tk.Button(content_frame, text="Create New User Account", command=create_account_window, width=30, height=2, bg="#2196F3", fg="white").pack(pady=5)
    tk.Button(content_frame, text="Modify User Account", command=modify_account_admin, width=30, height=2, bg="#FFC107", fg="black").pack(pady=5)
    tk.Button(content_frame, text="Delete User Account", command=delete_account_admin, width=30, height=2, bg="#F44336", fg="white").pack(pady=5)
    tk.Button(content_frame, text="Search for User Account", command=search_account_admin, width=30, height=2, bg="#009688", fg="white").pack(pady=5)
    tk.Button(content_frame, text="Logout from Admin", command=admin_logout, width=30, height=2, bg="#795548", fg="white").pack(pady=15)

def admin_logout():
    messagebox.showinfo("Info", "Logged out from Admin Panel successfully.")
    show_main_menu()

def view_all_accounts_admin():
    view_accounts_win = tk.Toplevel(root)
    view_accounts_win.title("All User Accounts")
    view_accounts_win.geometry("600x650")
    view_accounts_win.transient(root)
    view_accounts_win.grab_set()
    view_accounts_win.protocol("WM_DELETE_WINDOW", view_accounts_win.destroy)
    content_frame = tk.Frame(view_accounts_win, bg="#FBE9E7", bd=2, relief="groove")
    content_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER, relwidth=0.95, relheight=0.95)
    text_area = scrolledtext.ScrolledText(content_frame, wrap=tk.WORD, width=60, height=25)
    text_area.pack(padx=10, pady=10)
    text_area.config(state=tk.DISABLED)
    text_area.config(state=tk.NORMAL)
    text_area.delete(1.0, tk.END)
    text_area.insert(tk.END, "--- All User Accounts ---\n\n")
    if not accounts:
        text_area.insert(tk.END, "No accounts registered yet.\n")
    else:
        for i, acc in enumerate(accounts):
            text_area.insert(tk.END, f"\n--- Account Index: {i+1} ---\n")
            text_area.insert(tk.END, f"  Account Number: {acc.accountNumber}\n")
            text_area.insert(tk.END, f"  Account Holder Name: {acc.name}\n")
            text_area.insert(tk.END, f"  PIN: {acc.pin}\n")
            text_area.insert(tk.END, f"  Balance: Rs.{acc.balance:.2f}\n")
           

def delete_account_admin():
    if not accounts:
        messagebox.showinfo("Info", "No accounts to delete.")
        return
    acc_num_to_delete = simpledialog.askinteger("Delete Account", "Enter Account Number to delete:")
    if acc_num_to_delete is None:
        return
    index_to_delete = find_account(acc_num_to_delete)
    if index_to_delete != -1:
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete account {acc_num_to_delete} ({accounts[index_to_delete].name})?"):
            del accounts[index_to_delete]
            save_accounts()
            messagebox.showinfo("Success", f"Account {acc_num_to_delete} deleted successfully.")
    else:
        messagebox.showerror("Error", f"Account {acc_num_to_delete} not found.")

def modify_account_admin():
    if not accounts:
        messagebox.showinfo("Info", "No accounts to modify.")
        return
    acc_num_to_modify = simpledialog.askinteger("Modify Account", "Enter Account Number to modify:")
    if acc_num_to_modify is None:
        return
    index_to_modify = find_account(acc_num_to_modify)
    if index_to_modify == -1:
        messagebox.showerror("Error", f"Account {acc_num_to_modify} not found.")
        return
    modify_win = tk.Toplevel(root)
    modify_win.title(f"Modify Account: {acc_num_to_modify}")
    modify_win.geometry("400x300")
    modify_win.transient(root)
    modify_win.grab_set()
    modify_win.protocol("WM_DELETE_WINDOW", modify_win.destroy)
    content_frame = tk.Frame(modify_win, bg="#F0F8FF", bd=2, relief="groove")
    content_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER, relwidth=0.9, relheight=0.9)
    current_account = accounts[index_to_modify]
    tk.Label(content_frame, text=f"Modifying Account: {current_account.name} ({current_account.accountNumber})", bg="#F0F8FF").pack(pady=5)
    tk.Label(content_frame, text="New Name (leave blank to keep current):", bg="#F0F8FF").pack(pady=2)
    new_name_entry = tk.Entry(content_frame)
    new_name_entry.pack(pady=2)
    new_name_entry.insert(0, current_account.name)
    tk.Label(content_frame, text="New PIN (4 digits, leave blank to keep current):", bg="#F0F8FF").pack(pady=2)
    new_pin_entry = tk.Entry(content_frame, show="*")
    new_pin_entry.pack(pady=2)
    new_pin_entry.insert(0, str(current_account.pin))
    tk.Label(content_frame, text="New Balance (leave blank to keep current):", bg="#F0F8FF").pack(pady=2)
    new_balance_entry = tk.Entry(content_frame)
    new_balance_entry.pack(pady=2)
    new_balance_entry.insert(0, str(current_account.balance))

    def perform_modify():
        nonlocal modify_win
        try:
            new_name = new_name_entry.get().strip()
            new_pin_str = new_pin_entry.get().strip()
            new_balance_str = new_balance_entry.get().strip()
            changed = False
            if new_name and new_name != current_account.name:
                current_account.name = new_name
                changed = True
            if new_pin_str:
                new_pin = int(new_pin_str)
                if 1000 <= new_pin <= 9999 and new_pin != current_account.pin:
                    current_account.pin = new_pin
                    changed = True
                elif not (1000 <= new_pin <= 9999):
                    messagebox.showerror("Error", "Invalid new PIN. Must be a 4-digit number.")
                    return
            if new_balance_str:
                new_balance = float(new_balance_str)
                if new_balance >= 0 and new_balance != current_account.balance:
                    current_account.balance = new_balance
                    changed = True
                elif new_balance < 0:
                    messagebox.showerror("Error", "New balance cannot be negative.")
                    return
            if changed:
                save_accounts()
                messagebox.showinfo("Success", f"Account {acc_num_to_modify} modified successfully.")
            else:
                messagebox.showinfo("Info", "No changes made to the account.")
            modify_win.destroy()
        except ValueError:
            messagebox.showerror("Error", "Invalid input. Please ensure numbers are entered correctly.")
        except Exception as e:
            messagebox.showerror("Error", f"An unexpected error occurred: {e}")

    tk.Button(content_frame, text="Apply Changes", command=perform_modify, bg="#FFC107", fg="black").pack(pady=10)

def search_account_admin():
    if not accounts:
        messagebox.showinfo("Info", "No accounts to search.")
        return
    acc_num_to_search = simpledialog.askinteger("Search Account", "Enter Account Number to search:")
    if acc_num_to_search is None:
        return
    index = find_account(acc_num_to_search)
    if index != -1:
        account = accounts[index]
        search_details = f"Account Number: {account.accountNumber}\n" \
                         f"Name: {account.name}\n" \
                         f"PIN: {account.pin}\n" \
                         f"Balance: Rs.{account.balance:.2f}\n\n" \
                         f"--- Transaction History ---\n"
        current = account.history
        if current is None:
            search_details += "No transactions recorded."
        else:
            temp_list = []
            while current:
                temp_list.append(current)
                current = current.next
            for transaction in reversed(temp_list):
                timestamp_str = transaction.timestamp.strftime("%Y-%m-%d %H:%M:%S")
                if transaction.type == "TRANSFER_OUT" and hasattr(transaction, "recipient_account_number"):
                    search_details += f"{transaction.type:<12}: Rs.{transaction.amount:10.2f} to Acc:{transaction.recipient_account_number} on {timestamp_str}\n"
                elif transaction.type == "TRANSFER_IN" and hasattr(transaction, "recipient_account_number"):
                    search_details += f"{transaction.type:<12}: Rs.{transaction.amount:10.2f} from Acc:{transaction.recipient_account_number} on {timestamp_str}\n"
                else:
                    search_details += f"{transaction.type:<12}: Rs.{transaction.amount:10.2f} on {timestamp_str}\n"
        messagebox.showinfo(f"Account Found: {acc_num_to_search}", search_details)
    else:
        messagebox.showerror("Error", f"Account {acc_num_to_search} not found.")

# --- Application Startup and Shutdown ---
def on_closing():
    if messagebox.askokcancel("Exit", "Do you want to save data and exit?"):
        save_accounts()
        root.destroy()

# Load accounts when the application starts
load_accounts()
root.protocol("WM_DELETE_WINDOW", on_closing)
root.update_idletasks()
show_main_menu()
root.mainloop()