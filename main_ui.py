import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox, filedialog
import threading
from fb_scraper import FacebookScraper, export_data
import os

# Cấu hình giao diện hiện đại
ctk.set_appearance_mode("System")  # Hoặc "Dark", "Light"
ctk.set_default_color_theme("blue")  # Màu giống Facebook

class CrawlerApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Facebook Group Crawler - Premium Edition")
        self.geometry("750x550")
        
        # Tiêu đề
        self.title_label = ctk.CTkLabel(self, text="FACEBOOK GROUP CRAWLER", font=ctk.CTkFont(size=24, weight="bold"))
        self.title_label.pack(padx=20, pady=(20, 10))

        # Khung cài đặt chính (Input Frame)
        self.input_frame = ctk.CTkFrame(self)
        self.input_frame.pack(padx=20, pady=10, fill="x")

        # Row 1: URL & Scroll
        self.row1_frame = ctk.CTkFrame(self.input_frame, fg_color="transparent")
        self.row1_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(self.row1_frame, text="URL hoặc ID Group:").pack(side="left", padx=5)
        self.group_entry = ctk.CTkEntry(self.row1_frame, width=250, placeholder_text="Ví dụ: j2team.community")
        self.group_entry.insert(0, "j2team.community")
        self.group_entry.pack(side="left", padx=5)

        ctk.CTkLabel(self.row1_frame, text="Lượt lướt:").pack(side="left", padx=(20, 5))
        self.scroll_entry = ctk.CTkEntry(self.row1_frame, width=80)
        self.scroll_entry.insert(0, "5")
        self.scroll_entry.pack(side="left", padx=5)

        # Row 2: Cookies
        self.row2_frame = ctk.CTkFrame(self.input_frame, fg_color="transparent")
        self.row2_frame.pack(fill="x", padx=10, pady=(0, 10))

        ctk.CTkLabel(self.row2_frame, text="Nạp File Cookies:").pack(side="left", padx=5)
        self.cookie_entry = ctk.CTkEntry(self.row2_frame, width=320, placeholder_text="Chọn file txt hoặc json...")
        self.cookie_entry.pack(side="left", padx=5)
        self.btn_cookie = ctk.CTkButton(self.row2_frame, text="BROWSE", width=80, command=self.select_cookie_file)
        self.btn_cookie.pack(side="left", padx=5)

        # Row 3: Các Tuỳ Chọn Checkbox
        self.row3_frame = ctk.CTkFrame(self.input_frame, fg_color="transparent")
        self.row3_frame.pack(fill="x", padx=10, pady=(0, 10))

        self.auto_mode_var = ctk.BooleanVar(value=False)
        self.auto_checkbox = ctk.CTkCheckBox(self.row3_frame, text="Auto Monitor (24/24 ghi log)", variable=self.auto_mode_var)
        self.auto_checkbox.pack(side="left", padx=5)

        ctk.CTkLabel(self.row3_frame, text="Lặp (phút):").pack(side="left", padx=(10, 5))
        self.interval_entry = ctk.CTkEntry(self.row3_frame, width=60)
        self.interval_entry.insert(0, "15")
        self.interval_entry.pack(side="left", padx=5)

        self.headless_var = ctk.BooleanVar(value=True)
        self.headless_checkbox = ctk.CTkCheckBox(self.row3_frame, text="Chạy Ẩn (Headless)", variable=self.headless_var)
        self.headless_checkbox.pack(side="left", padx=(20, 10))

        # Hàng nút bấm Hành động
        self.btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.btn_frame.pack(pady=10)

        self.login_btn = ctk.CTkButton(self.btn_frame, text="👤 MỞ TRÌNH DUYỆT LOGIN", width=180, height=40,
                                       fg_color="#34B3F1", font=ctk.CTkFont(weight="bold"),
                                       command=self.open_login_browser)
        self.login_btn.pack(side="left", padx=10)

        self.start_btn = ctk.CTkButton(self.btn_frame, text="▶ BẮT ĐẦU CRAWL", width=180, height=40,
                                       fg_color="#1877F2", font=ctk.CTkFont(weight="bold"),
                                       command=self.start_crawl)
        self.start_btn.pack(side="left", padx=10)

        # Khung Text Log
        self.log_text = ctk.CTkTextbox(self, width=700, height=180, font=ctk.CTkFont("Consolas", 12))
        self.log_text.pack(padx=20, pady=10, fill="both", expand=True)
        self.log_text.configure(state="disabled")

        self.log_message("✅ Giao diện siêu mượt (Premium Editon) đã sẵn sàng!")

    def log_message(self, message):
        def append():
            self.log_text.configure(state="normal")
            self.log_text.insert("end", message + "\n")
            self.log_text.see("end")
            self.log_text.configure(state="disabled")
        self.after(0, append)

    def select_cookie_file(self):
        file_path = filedialog.askopenfilename(
            title="Chọn file Cookies",
            filetypes=(("Text files", "*.txt"), ("JSON files", "*.json"), ("All files", "*.*"))
        )
        if file_path:
            self.cookie_entry.delete(0, "end")
            self.cookie_entry.insert(0, file_path)

    def open_login_browser(self):
        self.login_btn.configure(state="disabled")
        self.start_btn.configure(state="disabled")
        self.log_text.configure(state="normal")
        self.log_text.delete(0.0, "end")
        self.log_text.configure(state="disabled")
        
        threading.Thread(target=self.run_login_task, daemon=True).start()

    def run_login_task(self):
        try:
            FacebookScraper.open_login_profile(self.log_message)
        except Exception as e:
            self.log_message(f"Lỗi khi mở Login: {e}")
        finally:
            self.after(0, lambda: self.login_btn.configure(state="normal"))
            self.after(0, lambda: self.start_btn.configure(state="normal"))

    def start_crawl(self):
        group_id = self.group_entry.get().strip()
        cookie_file = self.cookie_entry.get().strip()
        is_auto = self.auto_mode_var.get()
        is_headless = self.headless_var.get()
        if not cookie_file:
            cookie_file = None
        
        if "facebook.com/groups/" in group_id:
            group_id = group_id.split("facebook.com/groups/")[1].split("/")[0]
            
        try:
            scrolls = int(self.scroll_entry.get())
            interval = int(self.interval_entry.get())
        except ValueError:
            messagebox.showerror("Lỗi nhập liệu", "Số lượt lướt và khoảng cách phải là chữ số hợp lệ.")
            return
            
        if not group_id:
            messagebox.showerror("Lỗi nhập liệu", "Vui lòng nhập Group ID.")
            return

        self.start_btn.configure(state="disabled", text="⏳ ĐANG CHẠY...")
        self.login_btn.configure(state="disabled")
        self.log_text.configure(state="normal")
        self.log_text.delete(0.0, "end")
        self.log_text.configure(state="disabled")
        
        if is_auto:
            self.log_message(f"--- BẬT CHẾ ĐỘ GIÁM SÁT: Nhóm [{group_id}] mỗi {interval} phút ---")
        else:
            self.log_message(f"--- BẮT ĐẦU CHIẾN DỊCH: Nhóm [{group_id}] ---")
        
        threading.Thread(target=self.run_background_task, args=(group_id, scrolls, cookie_file, is_auto, interval, is_headless), daemon=True).start()

    def run_background_task(self, group_id, scrolls, cookie_file, is_auto, interval, is_headless):
        try:
            import time
            while True:
                scraper = FacebookScraper(group_id, max_scrolls=scrolls, ui_log_callback=self.log_message, cookies_file=cookie_file, headless=is_headless)
                posts = scraper.run()
                
                if posts:
                    self.log_message(f"\n--- ĐÃ LẤY THÀNH CÔNG {len(posts)} BÀI VIẾT ---")
                    if is_auto:
                        log_file = os.path.join(os.getcwd(), f'new_posts_log_{group_id}.txt')
                        with open(log_file, 'a', encoding='utf-8') as f:
                            for p in posts:
                                f.write("="*50 + "\n")
                                f.write(f"TIME: {p.get('scraped_time')}\n")
                                f.write(f"URL: {p.get('url', 'N/A')}\n")
                                if p.get('images'):
                                    f.write(f"IMAGES: {p.get('images')}\n")
                                f.write(f"CONTENT:\n{p.get('content_raw')}\n")
                        self.log_message(f"📁 Đã APPEND thêm {len(posts)} bài mới vào file: {log_file}")
                    else:
                        csv_path, json_path = export_data(posts, group_id)
                        self.log_message(f"📁 Đã xuất file CSV: {csv_path}")
                        self.after(0, lambda: messagebox.showinfo("Thành công", f"Đã thu thập xong {len(posts)} bài!\nLưu tại: {os.getcwd()}"))
                else:
                    self.log_message("\n--- KHÔNG CÓ BÀI VIẾT NÀO ĐƯỢC LẤY LẦN NÀY ---")
                    
                if not is_auto:
                    break
                    
                self.log_message(f"⏳ Đang nghỉ {interval} phút trước khi quét lại...")
                time.sleep(interval * 60)
                self.log_message("🔄 Bắt đầu vòng lặp mới...")
                
        except Exception as e:
            self.log_message(f"\n❌ LỖI NGHIÊM TRỌNG: {e}")
            if not is_auto:
                self.after(0, lambda: messagebox.showerror("Lỗi", str(e)))
            
        finally:
            self.after(0, lambda: self.start_btn.configure(state="normal", text="▶ BẮT ĐẦU LẠI"))
            self.after(0, lambda: self.login_btn.configure(state="normal"))

if __name__ == "__main__":
    app = CrawlerApp()
    app.mainloop()
