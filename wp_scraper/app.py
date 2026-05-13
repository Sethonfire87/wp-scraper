import streamlit as st
from logic import scrape_urls

# THE ENVELOPE: This MUST be the very first thing in the file
def generate_full_wxr(items_xml):
    header = (
        '<?xml version="1.0" encoding="UTF-8" ?>\n'
        '<rss version="2.0"\n'
        '\txmlns:excerpt="http://wordpress.org/export/1.2/excerpt/"\n'
        '\txmlns:content="http://purl.org/rss/1.0/modules/content/"\n'
        '\txmlns:wfw="http://wellformedweb.org/CommentAPI/"\n'
        '\txmlns:dc="http://purl.org/dc/elements/1.1/"\n'
        '\txmlns:wp="http://wordpress.org/export/1.2/"\n'
        '>\n'
        '<channel>\n'
        '\t<wp:wxr_version>1.2</wp:wxr_version>\n'
    )
    footer = '\n</channel>\n</rss>'
    return f"{header}{items_xml}{footer}"

st.set_page_config(page_title="WP Scraper")
st.title("WordPress Content Scraper")

urls_input = st.text_area("Paste URLs (one per line)", height=200)

if st.button("Generate WXR File"):
    if urls_input.strip():
        url_list = [u.strip() for u in urls_input.split('\n') if u.strip()]
        
        with st.spinner(f"Processing {len(url_list)} URLs..."):
            # Get just the <item> blocks from logic.py
            scraped_items = scrape_urls(url_list)
            
            # Wrap them in the required XML header/footer
            final_xml = generate_full_wxr(scraped_items)
            
            st.success("WXR Generated!")
            st.download_button(
                label="Download WXR File",
                data=final_xml,
                file_name="import_me.xml",
                mime="application/xml"
            )
    else:
        st.warning("Please enter some URLs.")