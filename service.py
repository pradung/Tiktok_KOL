import json
import os
import re
import requests
from urllib.parse import quote
from dotenv import load_dotenv
import streamlit as st

load_dotenv()

GRAPH_API_TOKEN = os.getenv("GRAPH_API_TOKEN")
GRAPH_API_BASE = "https://graph.facebook.com/v23.0"


def get_page_basic(url: str):
    username = url.split("/")[-1] or url.split("/")[-2]
    req_url = f"{GRAPH_API_BASE}/{username}"
    params = {"access_token": GRAPH_API_TOKEN}
    response = requests.get(req_url, params=params)
    response.raise_for_status()
    return response.json()


def get_page_with_posts(page_id: str, limit: int = 5):
    # ใช้ URL encoding ที่ถูกต้องสำหรับ fields parameter
    fields = f"name,about,description,posts.limit({limit}){{message}}"
    req_url = f"{GRAPH_API_BASE}/{page_id}"
    
    response = requests.get(
        req_url,
        params={
            "fields": fields,  # requests จะ encode ให้อัตโนมัติ
            "access_token": GRAPH_API_TOKEN
        }
    )
    response.raise_for_status()
    return response.json()


# หรือถ้าต้องการ manual encoding (แต่ไม่จำเป็น)
def get_page_with_posts_manual_encode(page_id: str, limit: int = 5):
    fields = f"name,about,description,posts.limit({limit}){{message}}"
    # Manual URL encode เหมือนใน curl command
    fields_encoded = quote(fields, safe=',.')
    
    req_url = f"{GRAPH_API_BASE}/{page_id}?fields={fields_encoded}&access_token={GRAPH_API_TOKEN}"
    
    response = requests.get(req_url)
    response.raise_for_status()
    return response.json()



def search_Tiktok_KOL(brand_data: dict):
    """
    ค้นหา TikTok KOL จาก brand classification data
    โดยใช้ industry_category และ keywords แยกส่ง request ทีละตัว
    """
    st.subheader("🔍 กำลังค้นหา TikTok KOL")
    
    # URL ของ API
    search_url = "http://127.0.0.1:5001/search"
    
    # Headers ตามที่กำหนด
    headers = {
        'Accept': '*/*',
        'Accept-Language': 'en-US,en;q=0.9',
        'Connection': 'keep-alive',
        'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
        'Origin': 'http://127.0.0.1:5001',
        'Referer': 'http://127.0.0.1:5001/',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36 Edg/139.0.0.0',
        'X-Requested-With': 'XMLHttpRequest'
    }
    
    # เก็บผลลัพธ์ทั้งหมด
    all_kol_results = {}
    search_terms = []
    
    # 1. เตรียม search terms
    if 'industry_category' in brand_data and brand_data['industry_category']:
        search_terms.append(('Industry Category', brand_data['industry_category']))
    
    if not search_terms:
        st.error("ไม่พบข้อมูลสำหรับการค้นหา (industry_category หรือ keywords)")
        return None
    
    # 2. วนลูปค้นหาแต่ละคำ
    for search_type, term in search_terms:
        st.write(f"🔎 กำลังค้นหา: **{search_type}** = '{term}'")
        
        # URL encode สำหรับภาษาไทย
        encoded_term = quote(term, safe='')
        
        post_data = f"search_term={encoded_term}&max_results=10&curl_command="
        
        try:
            # ส่ง request
            with st.spinner(f"ค้นหา {search_type}..."):
                response = requests.post(
                    search_url, 
                    data=post_data,
                    headers=headers,
                )
            
            if response.status_code == 200:
                try:
                    kol_data = response.json()
                    
                    if 'data' in kol_data and kol_data['data']:
                        all_kol_results[search_type] = {
                            'search_term': term,
                            'count': len(kol_data['data']),
                            'data': kol_data['data']
                        }
                        st.success(f"✅ พบ {len(kol_data['data'])} KOL จาก '{term}'")
                    else:
                        st.warning(f"⚠️ ไม่พบ KOL จาก '{term}'")
                        all_kol_results[search_type] = {
                            'search_term': term,
                            'count': 0,
                            'data': []
                        }
                        
                except json.JSONDecodeError as e:
                    st.error(f"❌ Error parsing JSON for '{term}': {e}")
                    st.code(response.text[:500])  
                    
            else:
                st.error(f"❌ API Error for '{term}': {response.status_code}")
                st.code(response.text[:500])
                
        except requests.exceptions.RequestException as e:
            st.error(f"❌ Request Error for '{term}': {e}")
    
    return all_kol_results
