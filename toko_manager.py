import json
import os
from datetime import datetime
from typing import List, Dict, Optional

# KONFIGURASI - Mudah dimodifikasi
class Config:
    DATA_FILE = "data_toko.json"
    CURRENCY = "Rp"
    TAX_RATE = 0.11  # PPN 11%
    DISCOUNT_THRESHOLD = 100000  # Minimal belanja untuk diskon
    DISCOUNT_RATE = 0.05  # Diskon 5%

# MODEL DATA

class Product:
    def __init__(self, id: str, name: str, price: float, stock: int, category: str):
        self.id = id
        self.name = name
        self.price = price
        self.stock = stock
        self.category = category
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "name": self.name,
            "price": self.price,
            "stock": self.stock,
            "category": self.category
        }
    
    @staticmethod
    def from_dict(data: Dict) -> 'Product':
        return Product(
            data["id"],
            data["name"],
            data["price"],
            data["stock"],
            data["category"]
        )

class Transaction:
    def __init__(self, trans_id: str, items: List[Dict], total: float, date: str):
        self.trans_id = trans_id
        self.items = items
        self.total = total
        self.date = date
    
    def to_dict(self) -> Dict:
        return {
            "trans_id": self.trans_id,
            "items": self.items,
            "total": self.total,
            "date": self.date
        }
    
    @staticmethod
    def from_dict(data: Dict) -> 'Transaction':
        return Transaction(
            data["trans_id"],
            data["items"],
            data["total"],
            data["date"]
        )

# MANAJEMEN DATA
class DataManager:
    @staticmethod
    def load_data() -> Dict:
        if os.path.exists(Config.DATA_FILE):
            with open(Config.DATA_FILE, 'r') as f:
                return json.load(f)
        return {"products": [], "transactions": []}
    
    @staticmethod
    def save_data(data: Dict):
        with open(Config.DATA_FILE, 'w') as f:
            json.dump(data, f, indent=2)

# LOGIKA BISNIS
class StoreManager:
    def __init__(self):
        self.data = DataManager.load_data()
        self.products = [Product.from_dict(p) for p in self.data.get("products", [])]
        self.transactions = [Transaction.from_dict(t) for t in self.data.get("transactions", [])]
    
    def save(self):
        self.data["products"] = [p.to_dict() for p in self.products]
        self.data["transactions"] = [t.to_dict() for t in self.transactions]
        DataManager.save_data(self.data)
    
    # Manajemen Produk
    def add_product(self, name: str, price: float, stock: int, category: str) -> Product:
        product_id = f"P{len(self.products) + 1:03d}"
        product = Product(product_id, name, price, stock, category)
        self.products.append(product)
        self.save()
        return product
    
    def get_product(self, product_id: str) -> Optional[Product]:
        return next((p for p in self.products if p.id == product_id), None)
    
    def update_stock(self, product_id: str, quantity: int):
        product = self.get_product(product_id)
        if product:
            product.stock += quantity
            self.save()
    
    def delete_product(self, product_id: str) -> bool:
        product = self.get_product(product_id)
        if product:
            self.products.remove(product)
            self.save()
            return True
        return False
    
    # Transaksi
    def create_transaction(self, cart: List[Dict]) -> Transaction:
        subtotal = sum(item["price"] * item["quantity"] for item in cart)
        
        # Hitung diskon
        discount = 0
        if subtotal >= Config.DISCOUNT_THRESHOLD:
            discount = subtotal * Config.DISCOUNT_RATE
        
        # Hitung pajak
        tax = (subtotal - discount) * Config.TAX_RATE
        total = subtotal - discount + tax
        
        # Buat transaksi
        trans_id = f"T{len(self.transactions) + 1:04d}"
        date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        transaction = Transaction(trans_id, cart, total, date)
        self.transactions.append(transaction)
        
        # Update stok
        for item in cart:
            self.update_stock(item["product_id"], -item["quantity"])
        
        self.save()
        return transaction
    
    # Laporan
    def get_sales_report(self) -> Dict:
        total_sales = sum(t.total for t in self.transactions)
        total_transactions = len(self.transactions)
        
        # Produk terlaris
        product_sales = {}
        for trans in self.transactions:
            for item in trans.items:
                pid = item["product_id"]
                qty = item["quantity"]
                product_sales[pid] = product_sales.get(pid, 0) + qty
        
        best_seller_id = max(product_sales.items(), key=lambda x: x[1])[0] if product_sales else None
        best_seller = self.get_product(best_seller_id) if best_seller_id else None
        
        return {
            "total_sales": total_sales,
            "total_transactions": total_transactions,
            "best_seller": best_seller.name if best_seller else "N/A",
            "total_products": len(self.products)
        }

# INTERFACE PENGGUNA
class StoreUI:
    def __init__(self):
        self.manager = StoreManager()
    
    def clear_screen(self):
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def display_menu(self):
        print("\n" + "="*50)
        print("    SISTEM MANAJEMEN TOKO")
        print("="*50)
        print("1. Kelola Produk")
        print("2. Transaksi Penjualan")
        print("3. Laporan")
        print("4. Keluar")
        print("="*50)
    
    def product_menu(self):
        while True:
            print("\n--- KELOLA PRODUK ---")
            print("1. Tambah Produk")
            print("2. Lihat Semua Produk")
            print("3. Update Stok")
            print("4. Hapus Produk")
            print("5. Kembali")
            
            choice = input("\nPilih: ")
            
            if choice == "1":
                self.add_product()
            elif choice == "2":
                self.list_products()
            elif choice == "3":
                self.update_stock()
            elif choice == "4":
                self.delete_product()
            elif choice == "5":
                break
    
    def add_product(self):
        print("\n--- TAMBAH PRODUK ---")
        name = input("Nama Produk: ")
        price = float(input("Harga: "))
        stock = int(input("Stok: "))
        category = input("Kategori: ")
        
        product = self.manager.add_product(name, price, stock, category)
        print(f"✓ Produk {product.name} berhasil ditambahkan dengan ID: {product.id}")
    
    def list_products(self):
        print("\n--- DAFTAR PRODUK ---")
        print(f"{'ID':<8} {'Nama':<20} {'Harga':<12} {'Stok':<8} {'Kategori'}")
        print("-" * 70)
        for p in self.manager.products:
            print(f"{p.id:<8} {p.name:<20} {Config.CURRENCY}{p.price:<10,.0f} {p.stock:<8} {p.category}")
    
    def update_stock(self):
        self.list_products()
        product_id = input("\nID Produk: ")
        quantity = int(input("Tambah/Kurang Stok (gunakan - untuk kurang): "))
        
        self.manager.update_stock(product_id, quantity)
        print("✓ Stok berhasil diupdate")
    
    def delete_product(self):
        self.list_products()
        product_id = input("\nID Produk yang akan dihapus: ")
        
        if self.manager.delete_product(product_id):
            print("✓ Produk berhasil dihapus")
        else:
            print("✗ Produk tidak ditemukan")
    
    def transaction_menu(self):
        print("\n--- TRANSAKSI PENJUALAN ---")
        self.list_products()
        
        cart = []
        while True:
            product_id = input("\nID Produk (atau 'selesai' untuk checkout): ")
            
            if product_id.lower() == 'selesai':
                break
            
            product = self.manager.get_product(product_id)
            if not product:
                print("✗ Produk tidak ditemukan")
                continue
            
            quantity = int(input(f"Jumlah (stok tersedia: {product.stock}): "))
            
            if quantity > product.stock:
                print("✗ Stok tidak mencukupi")
                continue
            
            cart.append({
                "product_id": product.id,
                "name": product.name,
                "price": product.price,
                "quantity": quantity
            })
            print(f"✓ {product.name} x{quantity} ditambahkan ke keranjang")
        
        if cart:
            self.checkout(cart)
    
    def checkout(self, cart: List[Dict]):
        print("\n" + "="*50)
        print("           STRUK PEMBELIAN")
        print("="*50)
        
        subtotal = 0
        for item in cart:
            total_item = item["price"] * item["quantity"]
            subtotal += total_item
            print(f"{item['name']:<25} {item['quantity']}x {Config.CURRENCY}{item['price']:,.0f}")
            print(f"{'':>30} {Config.CURRENCY}{total_item:,.0f}")
        
        print("-"*50)
        print(f"{'Subtotal:':<30} {Config.CURRENCY}{subtotal:,.0f}")
        
        discount = 0
        if subtotal >= Config.DISCOUNT_THRESHOLD:
            discount = subtotal * Config.DISCOUNT_RATE
            print(f"{'Diskon (5%):':<30} -{Config.CURRENCY}{discount:,.0f}")
        
        tax = (subtotal - discount) * Config.TAX_RATE
        print(f"{'Pajak (11%):':<30} {Config.CURRENCY}{tax:,.0f}")
        
        total = subtotal - discount + tax
        print("="*50)
        print(f"{'TOTAL:':<30} {Config.CURRENCY}{total:,.0f}")
        print("="*50)
        
        confirm = input("\nKonfirmasi transaksi? (y/n): ")
        if confirm.lower() == 'y':
            transaction = self.manager.create_transaction(cart)
            print(f"\n✓ Transaksi berhasil! ID: {transaction.trans_id}")
    
    def report_menu(self):
        print("\n--- LAPORAN PENJUALAN ---")
        report = self.manager.get_sales_report()
        
        print(f"Total Penjualan: {Config.CURRENCY}{report['total_sales']:,.0f}")
        print(f"Total Transaksi: {report['total_transactions']}")
        print(f"Produk Terlaris: {report['best_seller']}")
        print(f"Total Produk: {report['total_products']}")
    
    def run(self):
        while True:
            self.display_menu()
            choice = input("\nPilih menu: ")
            
            if choice == "1":
                self.product_menu()
            elif choice == "2":
                self.transaction_menu()
            elif choice == "3":
                self.report_menu()
            elif choice == "4":
                print("\nTerima kasih telah menggunakan sistem ini!")
                break
            else:
                print("Pilihan tidak valid!")

# MAIN PROGRAM
if __name__ == "__main__":
    app = StoreUI()
    app.run()
