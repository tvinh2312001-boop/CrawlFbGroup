from facebook_scraper import get_posts
import json
import csv
from datetime import datetime

def crawl_group_posts(group_id, num_pages=3, cookies_file=None):
    """
    Crawl bài viết từ Facebook Group.
    
    Args:
        group_id (str): ID của group hoặc tên group trên URL (VD: 'pythonvietnam' hoặc '123456789')
        num_pages (int): Số trang muốn lấy
        cookies_file (str): Đường dẫn đến file cookies (Netscape format). Cần thiết cho group kín hoặc để không bị block.
    """
    print(f"Đang bắt đầu crawl dữ liệu cho group: {group_id}...")
    
    posts_data = []
    
    # Cấu hình crawl
    kwargs = {"group": group_id, "pages": num_pages}
    if cookies_file:
        kwargs["cookies"] = cookies_file
        
    try:
        # Lấy dữ liệu
        for post in get_posts(**kwargs):
            if post:
                # Trích xuất các trường thông tin cần thiết
                post_info = {
                    'post_id': post.get('post_id'),
                    'text': post.get('text'),
                    'time': post.get('time').strftime('%Y-%m-%d %H:%M:%S') if post.get('time') else '',
                    'likes': post.get('likes'),
                    'comments': post.get('comments'),
                    'shares': post.get('shares'),
                    'post_url': post.get('post_url'),
                    'user_id': post.get('user_id'),
                    'username': post.get('username')
                }
                posts_data.append(post_info)
                print(f"[+] Đã lấy bài viết: {post_info['post_id']} - Lượt like: {post_info['likes']}")
                
    except Exception as e:
        print(f"Lỗi khi crawl: {e}")
        
    return posts_data

def save_to_csv(data, filename):
    if not data:
        print("Không có dữ liệu để lưu.")
        return
        
    keys = data[0].keys()
    with open(filename, 'w', newline='', encoding='utf-8') as output_file:
        dict_writer = csv.DictWriter(output_file, fieldnames=keys)
        dict_writer.writeheader()
        dict_writer.writerows(data)
    print(f"Đã lưu {len(data)} bài viết vào file {filename}")

def save_to_json(data, filename):
    if not data:
        return
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
    print(f"Đã lưu {len(data)} bài viết vào file {filename}")

if __name__ == "__main__":
    # Thay thế bằng ID group thực tế
    # Ví dụ url: https://www.facebook.com/groups/j2team.community
    # Thì GROUP_ID là 'j2team.community'
    GROUP_ID = "j2team.community" 
    
    # Số trang bạn muốn cuộn xuống (1 trang tương đương khoảng 3-5 bài)
    PAGES_TO_CRAWL = 3 
    
    # File cookies để vượt qua chặn đăng nhập của Facebook
    # Dùng tiện ích "Get cookies.txt LOCALLY" trên Chrome để export file cookies.txt
    COOKIES_FILE = "cookies.txt" 
    
    # Bắt đầu crawl
    posts = crawl_group_posts(GROUP_ID, PAGES_TO_CRAWL, COOKIES_FILE)
    
    if posts:
        # Lưu kết quả
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        save_to_csv(posts, f'fb_group_{GROUP_ID}_{timestamp}.csv')
        save_to_json(posts, f'fb_group_{GROUP_ID}_{timestamp}.json')
