"""
PHẦN 1: TÀI LIỆU THIẾT KẾ HỆ THỐNG (SYSTEM DESIGN DOCUMENT) - BLACKSMITH SYSTEM

1. Abstract Base Class (Lớp cơ sở trừu tượng):
- Lớp Equipment đóng vai trò làm giao diện lập trình chung (Interface) và bộ khung 
  pháp lý nghiêm ngặt cho toàn bộ các trang bị trong game. 
- Việc sử dụng @abstractmethod cho hàm calculate_total_damage() đảm bảo rằng bất kỳ 
  lập trình viên nào khi tạo thêm các lớp vũ khí mới (ví dụ: lớp Bow - Cung tên) bắt 
  buộc phải tự triển khai logic tính sát thương riêng của loại vũ khí đó. Nếu họ quên 
  ghi đè phương thức này, Python sẽ ngay lập tức chặn đứng hành vi khởi tạo đối tượng 
  và báo lỗi TypeError (Fail Fast) ngay khi chạy chương trình, thay vì để lỗi phát nổ 
  muộn lúc người chơi đang trải nghiệm.

2. Multiple Inheritance & MRO (Đa kế thừa và Thứ tự phân giải phương thức):
- Thứ tự MRO của lớp MagicSword: MagicSword -> Weapon -> MagicMixin -> Equipment -> ABC -> object
- Để đảm bảo toàn bộ thuộc tính của cả Weapon và MagicMixin được khởi tạo đầy đủ mà 
  không bị cơ chế MRO bỏ sót do xung đột danh sách tham số, hàm __init__ của MagicSword 
  sẽ trực tiếp định danh và kích hoạt tường minh các hàm khởi tạo của các lớp cha:
    Weapon.__init__(self, name, base_damage, upgrade_level)
    MagicMixin.__init__(self, magic_power)

3. Polymorphism (Tính đa hình):
- Ở Chức năng 1, vòng lặp duyệt kho đồ thể hiện tính đa hình bằng cách gọi phương thức 
  .calculate_total_damage() một cách đồng nhất trên mọi phần tử. 
- Nhờ Duck Typing, vòng lặp không cần sử dụng bất kỳ câu lệnh điều kiện if/else nào 
  để kiểm tra xem phần tử hiện tại thuộc kiểu Weapon hay MagicSword. Hệ thống sẽ tự 
  động liên kết và kích hoạt đúng thuật toán tính toán của lớp tương ứng tại thời điểm 
  chạy (Runtime).

4. Operator Overloading (Nạp chồng toán tử) - Mã giả cho __add__:
- Hàm __add__ nhận vào hai tham số: self (vũ khí hiện tại) và other (vũ khí được cộng).
- Mã giả (Pseudocode):
    Method __add__(self, other):
        If not isinstance(other, Equipment) Then:
            Print "Chỉ có thể dung hợp/so sánh giữa các trang bị!"
            Return NotImplemented
        EndIf
        
        # Dung hợp tạo ra Weapon mới theo quy tắc nghiệp vụ
        New_Name = "Fusion(" + self.name + " + " + other.name + ")"
        New_Base_Damage = self.base_damage + other.base_damage
        New_Upgrade_Level = self.upgrade_level + other.upgrade_level
        
        Return New Weapon(New_Name, New_Base_Damage, New_Upgrade_Level)
    EndMethod
================================================================================
"""

from abc import ABC, abstractmethod

class Equipment(ABC):
    @abstractmethod
    def calculate_total_damage(self):
        pass


class Weapon(Equipment):
    def __init__(self, name: str, base_damage: int, upgrade_level: int = 0):
        self.name = name
        self.base_damage = base_damage
        self.upgrade_level = upgrade_level

    def calculate_total_damage(self):
        return self.base_damage + (self.upgrade_level * 10)

    def __gt__(self, other):
        if not isinstance(other, Equipment):
            print("Chỉ có thể dung hợp/so sánh giữa các trang bị!")
            return NotImplemented
        return self.calculate_total_damage() > other.calculate_total_damage()

    def __add__(self, other):
        if not isinstance(other, Equipment):
            print("Chỉ có thể dung hợp/so sánh giữa các trang bị!")
            return NotImplemented
        
        new_name = f"Fusion({self.name.title()} + {other.name.title()})"
        new_base_damage = self.base_damage + other.base_damage
        new_upgrade_level = self.upgrade_level + other.upgrade_level
        return Weapon(new_name, new_base_damage, new_upgrade_level)


class MagicMixin:
    def __init__(self, magic_power: int):
        self.magic_power = magic_power

    def cast_glow(self):
        print("✨ Vũ khí phát sáng ma thuật!")


class MagicSword(Weapon, MagicMixin):
    def __init__(self, name: str, base_damage: int, upgrade_level: int, magic_power: int):
        Weapon.__init__(self, name, base_damage, upgrade_level)
        MagicMixin.__init__(self, magic_power)

    def calculate_total_damage(self):
        return Weapon.calculate_total_damage(self) + self.magic_power


def view_inventory(inventory):
    print("\n--- KHO VŨ KHÍ CỦA NGƯỜI CHƠI ---")
    if not inventory:
        print("Kho vũ khí hiện đang trống.")
        print("Vui lòng rèn vũ khí bằng Chức năng 2 hoặc Chức năng 3.")
        return

    print(f"{'STT':<5} | {'Tên vũ khí':<25} | {'Loại':<12} | {'Cấp':<5} | {'Sát thương tổng'}")
    print("-" * 70)
    for idx, item in enumerate(inventory, 1):
        item_type = item.__class__.__name__
        print(f"{idx:<5} | {item.name.title():<25} | {item_type:<12} | {item.upgrade_level:<5} | {item.calculate_total_damage()}")


def forge_weapon(inventory):
    print("\n--- RÈN VŨ KHÍ VẬT LÝ ---")
    name = input("Nhập tên vũ khí: ").strip()
    if not name:
        print("Tên vũ khí không được để trống!")
        return

    try:
        base_damage = int(input("Nhập sát thương gốc: "))
        if base_damage <= 0:
            print("Giá trị phải lớn hơn 0!")
            return

        upgrade_level = int(input("Nhập cấp cường hóa: "))
        if upgrade_level <= 0:
            print("Giá trị phải lớn hơn 0!")
            return

        new_weapon = Weapon(name, base_damage, upgrade_level)
        inventory.append(new_weapon)

        print("\n>> Rèn vũ khí vật lý thành công!")
        print(f"Tên vũ khí: {new_weapon.name.title()}")
        print("Loại: Weapon")
        print(f"Cấp cường hóa: {new_weapon.upgrade_level}")
        print(f"Sát thương tổng: {new_weapon.calculate_total_damage()}")

    except ValueError:
        print("Lỗi: Vui lòng nhập đúng định dạng số nguyên!")


def forge_magic_sword(inventory):
    print("\n--- RÈN KIẾM MA THUẬT ---")
    name = input("Nhập tên kiếm ma thuật: ").strip()
    if not name:
        print("Tên vũ khí không được để trống!")
        return

    try:
        base_damage = int(input("Nhập sát thương gốc: "))
        if base_damage <= 0:
            print("Giá trị phải lớn hơn 0!")
            return

        upgrade_level = int(input("Nhập cấp cường hóa: "))
        if upgrade_level <= 0:
            print("Giá trị phải lớn hơn 0!")
            return

        magic_power = int(input("Nhập sức mạnh phép thuật: "))
        if magic_power <= 0:
            print("Giá trị phải lớn hơn 0!")
            return

        new_sword = MagicSword(name, base_damage, upgrade_level, magic_power)
        inventory.append(new_sword)

        print("\n>> Rèn kiếm ma thuật thành công!")
        print(f"Tên vũ khí: {new_sword.name.title()}")
        print("Loại: MagicSword")
        print(f"Cấp cường hóa: {new_sword.upgrade_level}")
        print(f"Sát thương gốc: {new_sword.base_damage}")
        print(f"Sức mạnh phép thuật: {new_sword.magic_power}")
        print(f"Sát thương tổng: {new_sword.calculate_total_damage()}")
        new_sword.cast_glow()

    except ValueError:
        print("Lỗi: Vui lòng nhập đúng định dạng số nguyên!")


def appraise_weapons(inventory):
    print("\n--- THẨM ĐỊNH VŨ KHÍ ---")
    if len(inventory) < 2:
        print("Cần ít nhất 2 vũ khí trong kho để thẩm định!")
        return

    w1 = inventory[0]
    w2 = inventory[1]

    print("Vũ khí thứ nhất:")
    print(f"{w1.name.title()} | Loại: {w1.__class__.__name__} | Sát thương: {w1.calculate_total_damage()}\n")
    print("Vũ khí thứ hai:")
    print(f"{w2.name.title()} | Loại: {w2.__class__.__name__} | Sát thương: {w2.calculate_total_damage()}\n")

    if w1 > w2:
        print(f"Kết quả: {w1.name.title()} mạnh hơn {w2.name.title()}.")
    elif w2 > w1:
        print(f"Kết quả: {w2.name.title()} mạnh hơn {w1.name.title()}.")
    else:
        print("Kết quả: Hai vũ khí có sức mạnh ngang nhau.")


def fuse_weapons(inventory):
    print("\n--- DUNG HỢP VŨ KHÍ ---")
    if len(inventory) < 2:
        print("Cần ít nhất 2 vũ khí trong kho để dung hợp!")
        return

    print("Đang dung hợp 2 vũ khí đầu tiên trong kho...\n")
    w1 = inventory[0]
    w2 = inventory[1]

    print(f"Vũ khí 1: {w1.name.title()} | Cấp: {w1.upgrade_level} | Sát thương: {w1.calculate_total_damage()}")
    print(f"Vũ khí 2: {w2.name.title()} | Cấp: {w2.upgrade_level} | Sát thương: {w2.base_damage} (base_damage)")

    new_weapon = w1 + w2

    if new_weapon is not NotImplemented:
        inventory.pop(0)
        inventory.pop(0)
        inventory.append(new_weapon)

        print("\n>> Dung hợp vũ khí thành công!")
        print(f"Đã xóa khỏi kho: {w1.name.title()}")
        print(f"Đã xóa khỏi kho: {w2.name.title()}\n")
        print(f"Vũ khí mới: {new_weapon.name}")
        print("Loại: Weapon")
        print(f"Cấp cường hóa: {new_weapon.upgrade_level}")
        print(f"Sát thương tổng: {new_weapon.calculate_total_damage()}")


def display_menu():
    print("\n===== LÒ RÈN VŨ KHÍ RIKKEI STUDIOS ===================")
    print("1. Xem kho vũ khí & Sát thương tổng")
    print("2. Rèn Vũ khí Vật lý (Tạo Weapon)")
    print("3. Rèn Kiếm Ma Thuật (Tạo MagicSword)")
    print("4. Thẩm định vũ khí (So sánh lớn hơn)")
    print("5. Dung hợp vũ khí (Cộng dồn cấp độ)")
    print("6. Thoát game")
    print("======================================================")


def main():
    inventory = []
    while True:
        display_menu()
        choice = input("Chọn chức năng (1-6): ").strip()

        match choice:
            case "1":
                view_inventory(inventory)
            case "2":
                forge_weapon(inventory)
            case "3":
                forge_magic_sword(inventory)
            case "4":
                appraise_weapons(inventory)
            case "5":
                fuse_weapons(inventory)
            case "6":
                print("Thoát Lò Rèn. Hẹn gặp lại Anh hùng!")
                break
            case _:
                print("Lựa chọn không hợp lệ, vui lòng chọn lại!")


if __name__ == "__main__":
    main()