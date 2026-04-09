from playwright.sync_api import sync_playwright
import time
import random
import os
import csv
import json
from datetime import datetime

def random_sleep(min_sec=1.5, max_sec=4.5):
    """Nghỉ ngơi ngẫu nhiên để giống hành vi con người (đọc, khựng lại)"""
    time.sleep(random.uniform(min_sec, max_sec))

def parse_cookies_file(file_path):
    """Đọc file cookies định dạng JSON hoặc .txt (Netscape) để trích xuất cookie"""
    cookies = []
    try:
        if file_path.endswith('.json'):
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # Parse cho đúng chuẩn Playwright
                for c in data:
                    cookie = {
                        "name": c.get("name"),
                        "value": c.get("value"),
                        "domain": c.get("domain", ".facebook.com"),
                        "path": c.get("path", "/")
                    }
                    if "expirationDate" in c:
                        cookie["expires"] = int(c["expirationDate"])
                    cookies.append(cookie)
        else:
            # Parse chuẩn định dạng cookie.txt của Netscape
            with open(file_path, 'r', encoding='utf-8') as f:
                for line in f:
                    if line.startswith('#') or not line.strip():
                        continue
                    parts = line.strip().split('\t')
                    if len(parts) >= 7:
                        cookie = {
                            "domain": parts[0],
                            "path": parts[2],
                            "secure": parts[3] == 'TRUE',
                            "name": parts[5],
                            "value": parts[6]
                        }
                        if parts[4].isdigit() and int(parts[4]) > 0:
                            cookie["expires"] = int(parts[4])
                        cookies.append(cookie)
    except Exception as e:
        print(f"Lỗi parse cookie: {e}")
    return cookies

class FacebookScraper:
    def __init__(self, group_id="", max_scrolls=5, ui_log_callback=None, cookies_file=None, headless=False):
        self.group_id = group_id
        self.max_scrolls = max_scrolls
        self.ui_log_callback = ui_log_callback
        self.cookies_file = cookies_file
        self.headless = headless
        # Cấu hình thư mục lưu trữ profile Trình duyệt (để giữ Login Cookie)
        self.user_data_dir = os.path.join(os.getcwd(), "fb_profile")

    @staticmethod
    def open_login_profile(log_callback=None):
        """Mở browser độc lập chỉ để user tự tương tác, đăng nhập"""
        user_data_dir = os.path.join(os.getcwd(), "fb_profile")
        if log_callback:
            log_callback("Chuẩn bị mở trình duyệt để bạn tải nhập. Cửa sổ này thuộc về Tool. Hãy Login FB ngay trên đó.")
        
        with sync_playwright() as p:
            try:
                context = p.chromium.launch_persistent_context(
                    user_data_dir=user_data_dir,
                    headless=False,
                    viewport={"width": 1280, "height": 800}
                )
                page = context.pages[0] if context.pages else context.new_page()
                page.goto("https://www.facebook.com/")
                if log_callback:
                    log_callback("Trình duyệt đã mở. Bạn có thể thu nhỏ cửa sổ crawler này. Vui lòng đăng nhập FB ở trình duyệt lên. Khi nào xong hãy ấn dấu [X] để đóng Trình duyệt.")
                
                # Vòng lặp chờ cửa sổ đóng
                while len(context.pages) > 0:
                    time.sleep(1)
            except Exception as e:
                pass
            
            if log_callback:
                log_callback("Đã lưu lại các thao tác Profile. Bạn có thể bấm [BẮT ĐẦU CRAWL] 🚀")
        
    def log(self, text):
        """Hàm xuất log, hiển thị trên UI nếu có, nếu không in ra console."""
        log_time = datetime.now().strftime("%H:%M:%S")
        msg = f"[{log_time}] {text}"
        if self.ui_log_callback:
            self.ui_log_callback(msg)
        else:
            print(msg)
            
    def run(self):
        self.log("Đang khởi động trình duyệt theo dõi hành vi...")
        # Sử dụng Playwright ở chế độ đồng bộ
        with sync_playwright() as p:
            # Chạy Chrome/Edge nội bộ giữ lại Cache và Cookies
            browser_context = p.chromium.launch_persistent_context(
                user_data_dir=self.user_data_dir,
                headless=self.headless,
                viewport={"width": 1280, "height": 800},
                args=["--disable-notifications", "--mute-audio"]
            )
            
            page = browser_context.pages[0] if browser_context.pages else browser_context.new_page()
            
            # --- NẠP COOKIE TỪ FILE ---
            if self.cookies_file and os.path.exists(self.cookies_file):
                self.log(f"Đang nạp file Cookie từ {os.path.basename(self.cookies_file)}...")
                cookies_list = parse_cookies_file(self.cookies_file)
                if cookies_list:
                    browser_context.add_cookies(cookies_list)
                    self.log(f"Đã nạp thành công {len(cookies_list)} thông tin cookies vào trình duyệt!")
            
            # Ép URL hiện đúng bài theo thời gian thực (Mới nhất)
            url = f"https://www.facebook.com/groups/{self.group_id}/?sorting_setting=CHRONOLOGICAL"
            
            self.log(f"Đang truy cập URL (chế độ bài viết mới nhất): {url}")
            page.goto(url)
            self.log("Chờ trang web tải thành phần...")
            random_sleep(3, 5) # Đợi tải như người thật
            
            # Xử lý trường hợp chưa Đăng Nhập
            if "login" in page.url or page.locator("input[name='email']").is_visible():
                self.log("⚠️ CHÚ Ý: Phiên duyệt web chưa đăng nhập!")
                self.log("👉 Vui lòng sử dụng màn hình trình duyệt vừa hiện lên để tự Đăng Nhập vào Facebook.")
                self.log("⏳ Tool sẽ đợi tối đa 2 phút để bạn điền tài khoản...")
                try:
                    # Chờ cho đến khi khung chính của Facebook (role='main') xuất hiện tức là login xong
                    page.wait_for_selector("div[role='main']", timeout=120000)
                    self.log("✅ Đăng nhập thành công! Tool sẽ lưu phiên đăng nhập cho lần sau.")
                    # Điều hướng lại về group nếu login redirect đi chỗ khác
                    if "groups" not in page.url:
                        page.goto(url)
                        random_sleep(3, 5)
                except Exception as e:
                    self.log("❌ Chờ đăng nhập quá lâu. Tool sẽ tự đóng.")
                    browser_context.close()
                    return []

            self.log("Đã vảo Group! Bắt đầu tiến trình lướt Face như người thật (nghỉ ngẫu nhiên, xem bài).")
            
            posts_extracted = []
            seen_posts = set() # Tránh lưu trùng bài viết
            
            for i in range(self.max_scrolls):
                self.log(f"🔄 Đang cuộn màn hình... (Lượt {i+1}/{self.max_scrolls})")
                
                # Cuộn chuột vài nhịp ngắn giống người lướt tin
                for _ in range(random.randint(2, 4)):
                    page.mouse.wheel(0, random.randint(300, 800))
                    random_sleep(0.5, 1.2)
                
                # Tạm dừng lại như người đang đọc bài
                random_sleep(2, 5)
                
                # --- TÌM VÀ BẤM NÚT "XEM THÊM" ---
                try:
                    for btn_text in ["Xem thêm", "See more"]:
                        more_btns = page.locator(f'div[role="button"]:has-text("{btn_text}")').all()
                        for btn in more_btns:
                            try:
                                if btn.is_visible():
                                    btn.click(timeout=1000)
                                    random_sleep(0.5, 1)
                            except:
                                pass
                except:
                    pass

                # Lấy dữ liệu bài viết đang hiển thị trên màn hình
                try:
                    # Facebook thường gói các Post hiển thị trong thẻ có role='article'
                    articles = page.locator("div[role='article']").all()
                    count_new = 0
                    for article in articles:
                        try:
                            # 1. Trích xuất URL bài viết
                            post_url = ""
                            links = article.locator("a[role='link']").all()
                            for link in links:
                                try:
                                    href = link.get_attribute("href", timeout=500)
                                    if href and ("/posts/" in href or "/permalink/" in href or "multi_permalinks=" in href):
                                        # Chuẩn hoá URL, loại bỏ id tracking của FB
                                        clean_url = href.split('?')[0]
                                        if clean_url.startswith('/'):
                                            clean_url = "https://www.facebook.com" + clean_url
                                        post_url = clean_url
                                        break
                                except:
                                    pass
                            
                            # 2. Trích xuất VĂN BẢN (CHỈ LẤY BÀI MAIN, BỎ COMMENT)
                            # Dùng JS Evaluate để cắt gọn đoạn chữ nằm TRƯỚC thanh công cụ "Thích/Bình luận/Chia sẻ"
                            # Điều này đảm bảo 100% không bao giờ bị cắt dính vào Comment bên dưới
                            text_content = article.evaluate('''
                            (el) => {
                                // 1. Ưu tiên các Attribute Selector chuẩn xác của FB
                                const selectors = [
                                    'div[data-ad-comet-preview="message"]',
                                    'div[data-ad-preview="message"]',
                                    'div[data-testid="post_message"]'
                                ];
                                for (let s of selectors) {
                                    let node = el.querySelector(s);
                                    if (node && node.innerText.trim().length > 0) {
                                        return node.innerText.trim();
                                    }
                                }
                                
                                // 2. Nếu FB đổi cấu trúc ẩn thì cắt chữ theo khung nhìn màn hình
                                let text = el.innerText;
                                // Lấy từ đầu đến trước nút Thích/Bình luận của thanh Action Panel
                                let regex = /\\n(?:Thích|Like)\\n(?:Bình luận|Comment)\\n/;
                                let match = text.match(regex);
                                if (match) {
                                    return text.substring(0, match.index).trim();
                                }
                                
                                let parts = text.split(/\\n(?:Thích|Like)\\n/);
                                if (parts.length > 1) {
                                    return parts[0].trim();
                                }
                                
                                return text.trim();
                            }
                            ''')
                                        
                            # 3. Trích xuất HÌNH ẢNH (Bỏ qua Emoji / Avatar nhỏ)
                            image_urls = []
                            imgs = article.locator("img").all()
                            for img in imgs:
                                try:
                                    src = img.get_attribute("src", timeout=500)
                                    if src and "scontent" in src and "emoji" not in src:
                                        box = img.bounding_box()
                                        # Chọn mốc size > 80x80 pixels để lọc avatar và icon
                                        if box and box['width'] > 80 and box['height'] > 80:
                                            image_urls.append(src)
                                except:
                                    pass

                            if text_content and len(text_content.strip()) > 5: # Lọc các khối trắng ngắn
                                # Lấy URL làm ID mấu chốt, nếu ko có URL thì đành băm chữ
                                post_id = post_url if post_url else str(hash(text_content[:200]))
                                
                                if post_id not in seen_posts:
                                    seen_posts.add(post_id)
                                    count_new += 1
                                    
                                    # Cắt lấy 1 đoạn preview
                                    preview = text_content[:60].replace('\n', ' ') + "..."
                                    self.log(f"➤ Bài mới: {preview}")
                                    if post_url:
                                        self.log(f"   [Link]: {post_url}")
                                    if image_urls:
                                        self.log(f"   [Ảnh]: Lấy được {len(image_urls)} ảnh.")
                                    
                                    posts_extracted.append({
                                        "scraped_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                        "url": post_url,
                                        "content_raw": text_content,
                                        "images": ", ".join(image_urls),
                                        "length": len(text_content)
                                    })
                        except Exception as el_e:
                            pass # Bỏ qua lỗi item con
                    self.log(f"   (Tìm thấy {count_new} bài mới trong view này)")
                except Exception as e:
                    self.log(f"❌ Lỗi DOM khi đọc bài: {e}")
                    
            self.log("✅ Hoàn tất hành vi lướt web.")
            browser_context.close()
            return posts_extracted

def export_data(posts, group_id):
    if not posts:
        return None, None
        
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    csv_file = f'fb_group_{group_id}_{timestamp}.csv'
    json_file = f'fb_group_{group_id}_{timestamp}.json'
    
    # Xuất JSON
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(posts, f, ensure_ascii=False, indent=4)
        
    # Xuất CSV
    keys = posts[0].keys()
    with open(csv_file, 'w', newline='', encoding='utf-8') as output_file:
        dict_writer = csv.DictWriter(output_file, fieldnames=keys)
        dict_writer.writeheader()
        dict_writer.writerows(posts)
        
    return csv_file, json_file
