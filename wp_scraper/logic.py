import requests
from bs4 import BeautifulSoup
from datetime import datetime
import html

def scrape_urls(url_list):
    wxr_items = ""
    
    for url in url_list:
        url = url.strip()
        if not url:
            continue
        try:
            # Fetch the page
            response = requests.get(url, timeout=15)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # 1. Extract Title
            title_tag = soup.find('h2', class_='blog__post-title')
            title = title_tag.get_text(strip=True) if title_tag else "Untitled Post"
            
            # 2. Extract and Format Date
            # Target: "posted: Oct. 13, 2025."
            date_tag = soup.find('span', class_='blog__post-creation-date')
            if date_tag:
                raw_date = date_tag.get_text(strip=True)
                # Clean the string to "Oct 13, 2025"
                clean_date_str = raw_date.replace('posted:', '').replace('.', '').strip()
                dt_obj = datetime.strptime(clean_date_str, '%b %d, %Y')
                
                # Format for pubDate (RFC 822) and wp:post_date (MySQL format)
                wxr_pub_date = dt_obj.strftime('%a, %d %b %Y %H:%M:%S +0000')
                wp_post_date = dt_obj.strftime('%Y-%m-%d %H:%M:%S')
            else:
                # Fallback to now if date not found
                dt_now = datetime.now()
                wxr_pub_date = dt_now.strftime('%a, %d %b %Y %H:%M:%S +0000')
                wp_post_date = dt_now.strftime('%Y-%m-%d %H:%M:%S')
            
            # 3. Extract Content Body
            content_div = soup.find('div', class_='blog__post-content')
            content_body = "".join([str(item) for item in content_div.contents]) if content_div else ""
            
            # 4. Extract Categories (from the "Tags" section links)
            cat_container = soup.find('span', class_='blog__post-category')
            categories = [a.get_text(strip=True) for a in cat_container.find_all('a')] if cat_container else []
            
            # 5. Extract Featured Image
            img_tag = soup.find('img', class_='blog__image')
            featured_img = img_tag['src'] if img_tag else ""
            
            # 6. Build the WXR Item string
            item_xml = f"""
    <item>
        <title>{html.escape(title)}</title>
        <link>{url}</link>
        <pubDate>{wxr_pub_date}</pubDate>
        <dc:creator><![CDATA[admin]]></dc:creator>
        <guid isPermaLink="false">{url}</guid>
        <description></description>
        <content:encoded><![CDATA[{content_body}]]></content:encoded>
        <wp:post_date><![CDATA[{wp_post_date}]]></wp:post_date>
        <wp:post_date_gmt><![CDATA[{wp_post_date}]]></wp:post_date_gmt>
        <wp:post_type><![CDATA[post]]></wp:post_type>
        <wp:status><![CDATA[publish]]></wp:status>
        <wp:is_sticky>0</wp:is_sticky>
"""
            # Inject Categories as WordPress Categories
            for cat in categories:
                slug = cat.lower().replace(" ", "-")
                item_xml += f'\t\t<category domain="category" nicename="{slug}"><![CDATA[{cat}]]></category>\n'
            
            # Inject Featured Image URL into Post Meta
            if featured_img:
                item_xml += f"""
        <wp:postmeta>
            <wp:meta_key><![CDATA[_featured_image_url]]></wp:meta_key>
            <wp:meta_value><![CDATA[{featured_img}]]></wp:meta_value>
        </wp:postmeta>
"""
            item_xml += "\t</item>"
            wxr_items += item_xml
            
        except Exception as e:
            print(f"Error processing {url}: {e}")
            
    return wxr_items