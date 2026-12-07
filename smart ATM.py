import json
import os
import hashlib
import getpass

FILE_NAME = "accounts.json"

def hash_pin(pin):
    # PIN la secure code madhe badalto, file madhe ughad disat nahi
    return hashlib.sha256(pin.encode()).hexdigest()

class Account:
    def __init__(self, acc_no, name, pin, balance=0):
        self.acc_no = acc_no
        self.name = name
        self.pin_hash = hash_pin(pin)
        self.balance = balance
        self.history = []

    def to_dict(self):
        return {
            "acc_no": self.acc_no,
            "name": self.name,
            "pin_hash": self.pin_hash,
            "balance": self.balance,
            "history": self.history
        }

class ATM:
    def __init__(self):
        self.accounts = self.load_data()
        self.current_user = None

    def load_data(self):
        if not os.path.exists(FILE_NAME):
            return {}
        try:
            with open(FILE_NAME, "r") as f:
                return json.load(f)
        except:
            return {}

    def save_data(self):
        with open(FILE_NAME, "w") as f:
            json.dump(self.accounts, f, indent=4)

    def create_account(self):
        print("\n--- New Account ---")
        acc_no = input("Account Number: ")
        if acc_no in self.accounts:
            print("Ha account aadhi pasun aahe!")
            return
        name = input("Nav: ")
        pin = input("PIN set kara (4 anki): ")
        if len(pin) != 4 or not pin.isdigit():
            print("PIN fakt 4 anki number pahije!")
            return
        acc = Account(acc_no, name, pin, 0)
        self.accounts[acc_no] = acc.to_dict()
        self.save_data()
        print("Account Successfully banla! 🎉")

    def login(self):
        print("\n--- ATM Login ---")
        acc_no = input("Account Number: ")
        if acc_no not in self.accounts:
            print("Account sapadla nahi!")
            return False
        attempts = 3
        while attempts > 0:
            pin = input("PIN taka: ")
            # Juna data asel tar pan chalto (pin / pin_hash donhi check)
            stored = self.accounts[acc_no]
            ok = False
            if "pin_hash" in stored:
                if hash_pin(pin) == stored["pin_hash"]:
                    ok = True
            elif stored.get("pin") == pin:
                ok = True
            if ok:
                self.current_user = acc_no
                print(f"\nWelcome, {stored['name']}!")
                return True
            else:
                attempts -= 1
                print(f"Chukicha PIN! Rahilele prayatna: {attempts}")
        print("Card Block zala! 3 chukiche prayatna.")
        return False

    def deposit(self):
        try:
            amount = float(input("Deposit kiti? Rs. "))
            if amount <= 0:
                print("Amount 0 peksha jast pahije.")
                return
            user = self.accounts[self.current_user]
            user["balance"] += amount
            user["history"].append(f"Deposit: +Rs.{amount}")
            self.save_data()
            print(f"Deposit Zala! New Balance: Rs.{user['balance']}")
        except ValueError:
            print("Fakt number taka!")

    def withdraw(self):
        try:
            amount = float(input("Withdraw kiti? Rs. "))
            user = self.accounts[self.current_user]
            if amount <= 0:
                print("Valid amount taka.")
            elif amount > user["balance"]:
                print("Balance kami aahe!")
            else:
                user["balance"] -= amount
                user["history"].append(f"Withdraw: -Rs.{amount}")
                self.save_data()
                print(f"Paise ghya! Rahilela Balance: Rs.{user['balance']}")
        except ValueError:
            print("Fakt number taka!")

    def transfer(self):
        print("\n--- Money Transfer ---")
        to_acc = input("Kuthlya Account la pathvayche? Acc No: ")
        if to_acc not in self.accounts:
            print("To account sapadla nahi!")
            return
        if to_acc == self.current_user:
            print("Swatahla transfer nahi karu shakat!")
            return
        try:
            amount = float(input("Kiti pathvayche? Rs. "))
            me = self.accounts[self.current_user]
            other = self.accounts[to_acc]
            if amount <= 0:
                print("Valid amount taka.")
            elif amount > me["balance"]:
                print("Balance kami aahe!")
            else:
                me["balance"] -= amount
                other["balance"] += amount
                me["history"].append(f"Transfer to {to_acc}: -Rs.{amount}")
                other["history"].append(f"Transfer from {me['acc_no']}: +Rs.{amount}")
                self.save_data()
                print(f"Transfer Zala! Tumcha Balance: Rs.{me['balance']}")
                print(f"To: {other['name']} ({to_acc})")
        except ValueError:
            print("Fakt number taka!")

    def change_pin(self):
        print("\n--- Change PIN ---")
        old = input("Juna PIN taka: ")
        user = self.accounts[self.current_user]
        # Check juna PIN
        stored_ok = False
        if "pin_hash" in user and hash_pin(old) == user["pin_hash"]:
            stored_ok = True
        elif user.get("pin") == old:
            stored_ok = True
        if not stored_ok:
            print("Juna PIN chukicha!")
            return
        new = input("Nava PIN (4 anki): ")
        if len(new) != 4 or not new.isdigit():
            print("PIN fakt 4 anki number pahije!")
            return
        user["pin_hash"] = hash_pin(new)
        if "pin" in user:
            del user["pin"]
        self.save_data()
        print("PIN badalala! 🎉 Pudchya veli nava PIN ne login kara.")

    def check_balance(self):
        user = self.accounts[self.current_user]
        print(f"\nTumcha Balance: Rs.{user['balance']}")

    def mini_statement(self):
        user = self.accounts[self.current_user]
        print("\n--- Mini Statement (Last 10) ---")
        if not user["history"]:
            print("Kahi transaction nahi.")
        else:
            for t in user["history"][-10:]:
                print(t)
        print(f"Total Balance: Rs.{user['balance']}")

    def run(self):
        while True:
            print("\n===== SMART ATM - Job Ready =====")
            print("1. New Account")
            print("2. Login")
            print("3. Exit")
            choice = input("Choice nivda: ")
            if choice == "1":
                self.create_account()
            elif choice == "2":
                if self.login():
                    self.user_menu()
            elif choice == "3":
                print("Dhanyavad! Parat ya. 🙏")
                break
            else:
                print("Chukichi choice!")

    def user_menu(self):
        while True:
            print("\n--- Banking Menu ---")
            print("1. Deposit")
            print("2. Withdraw")
            print("3. Transfer Money")
            print("4. Check Balance")
            print("5. Mini Statement")
            print("6. Change PIN")
            print("7. Logout")
            ch = input("Choice: ")
            if ch == "1":
                self.deposit()
            elif ch == "2":
                self.withdraw()
            elif ch == "3":
                self.transfer()
            elif ch == "4":
                self.check_balance()
            elif ch == "5":
                self.mini_statement()
            elif ch == "6":
                self.change_pin()
            elif ch == "7":
                print("Logout zala!")
                self.current_user = None
                break
            else:
                print("Chukichi choice!")

if __name__ == "__main__":
    atm = ATM()
    atm.run()