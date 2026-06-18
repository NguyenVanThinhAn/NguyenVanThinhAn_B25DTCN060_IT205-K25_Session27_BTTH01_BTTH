from abc import ABC, abstractmethod

class BaseAccount(ABC):
    bank_name = "Vietcombank"
    acc_type = "BaseAccount"

    def __init__(self, account_num, name):
        self.account_num = account_num
        self.name = name
        self.balance = 10000000

    @property
    def balance(self):
        return self.__balance
    
    @balance.setter
    def balance(self, new_balance):
        if new_balance < 0 and self.acc_type != "CreditAccount":
            raise ValueError("Balance không được âm (trừ tài khoản tín dụng)")
        self.__balance = new_balance
    
    @abstractmethod
    def deposit(self, amount):
        pass
    
    @abstractmethod
    def withdraw(self, amount):
        pass
    
    def __add__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance + other.balance
    
    def __lt__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance < other.balance
    
    @staticmethod
    def validate_account_number(account_number):
        return account_number.isdigit() and len(account_number) == 10
    
    @classmethod
    def update_bank_name(cls, new_name):
        if new_name:
            cls.bank_name = new_name
    
    @staticmethod
    def get_data_index(data_list, acc_num):
        for i, data in enumerate(data_list):
            if data.account_num == acc_num:
                return i
        return -1
    
    def acc_info(self):
        return {
            "Loại tài khoản:": self.acc_type,
            "Ngân hàng:": self.bank_name,
            "Số tài khoản:": self.account_num,
            "Chủ tài khoản:": self.name,
            "Số dư:": f"{self.balance:,.0f} VND"
        }
        
class SavingsAccount(BaseAccount):
    acc_type = "SavingsAccount"
    interest_rate = 0.05
    
    def __init__(self, account_num, name):
        super().__init__(account_num, name)
    
    def deposit(self, amount):
        try:
            amount = float(amount)
            if amount <= 0:
                raise ValueError("Số tiền nạp phải lớn hơn 0")
        except Exception as e:
            print(f"Lỗi: {e}")
            return False
        
        self.balance += amount
        return True
    
    def withdraw(self, amount):
        try:
            amount = float(amount)
            if amount <= 0:
                raise ValueError("Số tiền rút phải lớn hơn 0")
            if amount > self.balance:
                raise ValueError("Số tiền rút lớn hơn số dư tài khoản")
        except Exception as e:
            print(f"Lỗi: {e}")
            return False
        
        tax = amount * 0.02
        self.balance -= (amount + tax)
        return True
    
    def apply_interest(self):
        self.balance += self.balance * self.interest_rate
    
    def acc_info(self):
        result = super().acc_info()
        result["Lãi suất:"] = f"{self.interest_rate * 100}% / năm"
        return result
    
class CreditAccount(BaseAccount):
    acc_type = "CreditAccount"
    credit_limit = 20000000

    def __init__(self, account_num, name):
        super().__init__(account_num, name)
        self.balance = 0
    
    def deposit(self, amount):
        try:
            amount = float(amount)
            if amount <= 0:
                raise ValueError("Số tiền nạp phải lớn hơn 0")
        except Exception as e:
            print(f"Lỗi: {e}")
            return False
        self.balance += amount
        return True

    def withdraw(self, amount):
        try:
            amount = float(amount)
            if amount <= 0:
                raise ValueError("Số tiền rút phải lớn hơn 0")
            if (self.balance - amount) < -self.credit_limit:
                raise ValueError("Vượt quá hạn mức thấu chi cho phép")
        except Exception as e:
            print(f"Lỗi: {e}")
            return False
        
        self.balance -= amount
        return True

class DigitalPremiumMixin:
    def cashback_reward(self, amount):
        if amount > 5000000:
            return amount * 0.01
        return 0
        
class HybridAccount(SavingsAccount, DigitalPremiumMixin):
    acc_type = "HybridAccount"
    def __init__(self, account_num, name):
        super().__init__(account_num, name)
    
    def deposit(self, amount):
        result = super().deposit(amount)
        if result:
            cashback = self.cashback_reward(amount)
            if cashback > 0:
                self.balance += cashback
        return result
    
    def withdraw(self, amount):
        return super().withdraw(amount)

class VNPayGateway:
    def execute_pay(self, account, amount):
        print(f"[Hệ thống VNPay]: Đang kết nối tới tài khoản {account.account_num}...")
        return True

class ViettelMoneyGateway:
    def execute_pay(self, account, amount):
        print(f"[Hệ thống Viettel Money]: Đang kết nối tới tài khoản {account.account_num}...")
        return True

def process_payment(payment_gateway, account, amount):
    if not hasattr(payment_gateway, 'execute_pay') or not callable(payment_gateway.execute_pay):
        print("Lỗi: Cổng thanh toán không hợp lệ hoặc chưa được tích hợp")
        return
    
    print("Xác thực thanh toán bằng Duck Typing thành công!")
    payment_gateway.execute_pay(account, amount)
    if account.withdraw(amount):
        print(f"Tài khoản đã thanh toán hóa đơn giá trị: {amount:,.0f} VND.")
        print(f"Số dư mới: {account.balance:,.0f} VND.")


accounts = [
    HybridAccount("0123456789", "HOANG VAN DUC"),
    SavingsAccount("0987654321", "TRAN THI BINH")
]
accounts[1].balance = 15000000
current_account = 0

while True:
    select = input("""
===== VIETCOMBANK DIGIBANK PRO SIMULATOR =====
1. Mở tài khoản mới (Chọn loại tài khoản)
2. Xem thông tin & Kiểm tra thứ tự kế thừa (MRO)
3. Giao dịch Nạp / Rút tiền & Tính điểm thưởng (Đa hình)
4. Tích lũy / Áp dụng lãi suất định kỳ
5. Kiểm tra tính năng gộp tài khoản & So sánh (Overloading)
6. Thanh toán hóa đơn qua Cổng trung gian (Duck Typing)
7. Thoát chương trình
==============================================
Chọn chức năng (1-7): """).strip()
    
    def account_validate():
        if current_account is None or current_account == -1:
            print("Hệ thống chưa có thông tin tài khoản. Vui lòng mở tài khoản ở Chức năng 1 trước.")
            return False
        return True
    
    match select:
        case "1":
            choice = input("""
--- CHỌN LOẠI TÀI KHOẢN ---
1. Savings Account (Tài khoản Tiết kiệm)
2. Credit Account (Tài khoản Tín dụng)
3. Hybrid Account (Tài khoản Đa năng)
Chọn loại tài khoản (1-3): """).strip()
            
            def acc_info_in():
                while True:
                    acc_num = input("Nhập số tài khoản 10 chữ số: ").strip()
                    if not BaseAccount.validate_account_number(acc_num):
                        print("Số tài khoản không hợp lệ! Phải gồm đúng 10 chữ số.")
                        continue
                    if BaseAccount.get_data_index(accounts, acc_num) >= 0:
                        print("Số tài khoản đã tồn tại!")
                        continue
                    break

                while True:
                    acc_name = input("Nhập tên chủ tài khoản: ").strip().upper()
                    if not acc_name:
                        print("Tên không được để rỗng!")
                        continue
                    break

                return acc_num, acc_name

            if choice in ["1", "2", "3"]:
                acc_num, acc_name = acc_info_in()
                new_account = None

                if choice in ["1", "3"]:
                    while True:
                        try:
                            interest_rate_in = float(input("Nhập lãi suất năm (ví dụ 0.05): "))
                            if interest_rate_in <= 0:
                                raise ValueError("Giá trị phải lớn hơn 0")
                            break
                        except Exception:
                            print("Lãi suất phải lớn hơn 0 và phải là số")
                    
                    if choice == "1":
                        new_account = SavingsAccount(acc_num, acc_name)
                        print("\nMở tài khoản Tiết kiệm thành công!")
                    else:
                        new_account = HybridAccount(acc_num, acc_name)
                        print("\nMở tài khoản Đa năng (Hybrid) thành công!")
                    new_account.interest_rate = interest_rate_in
                    accounts.append(new_account)
                
                elif choice == "2":
                    new_account = CreditAccount(acc_num, acc_name)
                    accounts.append(new_account)
                    print("\nMở tài khoản Tín dụng thành công!")
                
                print(f"Chủ tài khoản: {new_account.name}")
                current_account = BaseAccount.get_data_index(accounts, acc_num)
            else:
                print("Lựa chọn loại tài khoản không hợp lệ.")

        case "2":
            if not account_validate():
                continue
            acc = accounts[current_account]
            acc_info = acc.acc_info()
            print("\n--- THÔNG TIN TÀI KHOẢN HIỆN TẠI ---")
            for key, val in acc_info.items():
                print(f"{key} {val}")
            
            mro_list = [cls.__name__ for cls in acc.__class__.__mro__]
            print("Thứ tự kế thừa (MRO):", " -> ".join(mro_list))

        case "3":
            if not account_validate():
                continue
            choice = input("""
--- GIAO DỊCH NẠP / RÚT TIỀN ---
1. Nạp tiền
2. Rút tiền
Chọn giao dịch (1-2): """).strip()
            
            def get_amount(is_withdraw):
                action = "cần rút" if is_withdraw else "nạp"
                while True:
                    try:
                        amt = float(input(f"Nhập số tiền {action}: "))
                        if amt <= 0:
                            raise ValueError("Giá trị phải lớn hơn 0")
                        return amt
                    except Exception:
                        print("Số tiền cần lớn hơn 0 và là số")
            
            acc = accounts[current_account]
            if choice == "1":
                amount_in = get_amount(False)
                if isinstance(acc, HybridAccount):
                    if acc.deposit(amount_in):
                        print("Nạp tiền thành công!")
                        cashback = acc.cashback_reward(amount_in)
                        if cashback > 0:
                            print(f"[Ưu đãi Premium]: Bạn được hoàn tiền 1% ({cashback:,.0f} VND) vào tài khoản!")
                        print(f"Số dư mới: {acc.balance:,.0f} VND")
                else:
                    if acc.deposit(amount_in):
                        print("Nạp tiền thành công!")
                        print(f"Số dư mới: {acc.balance:,.0f} VND")
                        
            elif choice == "2":
                amount_in = get_amount(True)
                if isinstance(acc, CreditAccount):
                    if acc.withdraw(amount_in):
                        print("Rút tiền thành công! (Sử dụng hạn mức thấu chi)")
                        print(f"Số tiền rút: {amount_in:,.0f} VND")
                        print(f"Số dư hiện tại: {acc.balance:,.0f} VND")
                else:
                    if acc.withdraw(amount_in):
                        print("Rút tiền thành công!")
                        print(f"Số tiền rút: {amount_in:,.0f} VND")
                        print(f"Phí phạt rút trước hạn (2%): {amount_in * 0.02:,.0f} VND")
                        print(f"Số dư còn lại: {acc.balance:,.0f} VND")

        case "4":
            if not account_validate():
                continue
            acc = accounts[current_account]
            if isinstance(acc, SavingsAccount):
                old_balance = acc.balance
                acc.apply_interest()
                interest_earned = acc.balance - old_balance
                print("\n--- TÍNH LÃI ĐỊNH KỲ ---")
                print(f"Số dư trước tính lãi: {old_balance:,.0f} VND")
                print(f"Lãi suất năm: {acc.interest_rate * 100}%")
                print(f"Tiền lãi nhận được: +{interest_earned:,.0f} VND")
                print(f"Số dư mới sau khi cộng lãi: {acc.balance:,.0f} VND")
            else:
                print("Tài khoản này không hỗ trợ tính năng sinh lãi định kỳ.")

        case "5":
            if not account_validate():
                continue
            acc_A = accounts[current_account]
            print("\n--- ĐỒNG BỘ & SO SÁNH TÀI KHOẢN (OPERATOR OVERLOADING) ---")
            print(f"Tài khoản hiện tại (A): {acc_A.name} (Số dư: {acc_A.balance:,.0f} VND)")
            acc_num_B = input("Chọn tài khoản đối ứng (B) bằng số tài khoản từ danh sách hệ thống: ")
            
            idx_B = BaseAccount.get_data_index(accounts, acc_num_B)
            if idx_B == -1:
                print("Không tìm thấy tài khoản đối ứng trong hệ thống.")
            else:
                acc_B = accounts[idx_B]
                print(f"Tài khoản đối ứng (B): {acc_B.name} (Số dư: {acc_B.balance:,.0f} VND)")
                
                if acc_A < acc_B:
                    print("[Kết quả So sánh (__lt__)]: Số dư tài khoản A NHỎ HƠN số dư tài khoản B.")
                else:
                    print("[Kết quả So sánh (__lt__)]: Số dư tài khoản A KHÔNG NHỎ HƠN số dư tài khoản B.")
                
                total_balance = acc_A + acc_B
                print(f"[Kết quả Tổng hợp (__add__)]: Tổng số tiền sở hữu của cả 2 tài khoản là: {total_balance:,.0f} VND.")

        case "6":
            if not account_validate():
                continue
            print("\n--- THANH TOÁN HÓA ĐƠN QUA CỔNG TRUNG GIAN ---")
            print("1. Thanh toán qua VNPay\n2. Thanh toán qua Viettel Money")
            gw_choice = input("Chọn cổng thanh toán (1-2): ").strip()
            
            try:
                amt_str = float(input("Nhập số tiền hóa đơn: "))
                acc = accounts[current_account]
                
                if gw_choice == "1":
                    gateway = VNPayGateway()
                elif gw_choice == "2":
                    gateway = ViettelMoneyGateway()
                else:
                    print("Lựa chọn cổng thanh toán không hợp lệ.")
                    continue
                
                process_payment(gateway, acc, amt_str)
            except ValueError:
                print("Số tiền hóa đơn không hợp lệ.")

        case "7":
            print("\nCảm ơn đã trải nghiệm hệ thống Vietcombank Digibank Pro Simulator!")
            break

        case _:
            print("Chức năng không hợp lệ, vui lòng chọn lại.")