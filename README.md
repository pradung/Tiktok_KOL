# TikTok KOL Finder

TikTok KOL Finder เป็นแอปพลิเคชัน Streamlit ที่ช่วยในการค้นหาและวิเคราะห์ Influencer (KOL - Key Opinion Leader) บน TikTok ที่เหมาะสมกับแบรนด์ของคุณ โดยใช้ AI ในการวิเคราะห์และจัดอันดับ

## 🌟 Features

- **การวิเคราะห์แบรนด์อัตโนมัติ**: วิเคราะห์ข้อมูลแบรนด์จาก Facebook Page และ/หรือ Website
- **การค้นหา KOL อัจฉริยะ**: ค้นหา KOL ที่เหมาะสมจากหลายหมวดหมู่
- **การวิเคราะห์ข้อมูลเชิงลึก**: แสดงข้อมูลสถิติ, กราฟ และการวิเคราะห์ประสิทธิภาพ
- **ระบบจัดอันดับ ML**: คำนวณคะแนนความเหมาะสมโดยใช้หลายปัจจัย
- **Dashboard แบบ Interactive**: แสดงผลข้อมูลในรูปแบบที่เข้าใจง่าย

## 🛠️ การติดตั้ง

1. Clone repository:
```bash
git clone https://github.com/pradung/Tiktok_KOL.git
cd Tiktok_KOL
```

2. ติดตั้ง dependencies:
```bash
pip install -r requirements.txt
```

3. สร้างไฟล์ .env และเพิ่ม API keys:
```env
GRAPH_API_TOKEN=your_facebook_graph_api_token
OPENAI_API_KEY=your_openai_api_key
```

## 🚀 การใช้งาน

1. รัน Streamlit app:
```bash
streamlit run main.py
```

2. เปิดเบราว์เซอร์ที่ URL: http://localhost:8501

3. ใส่ข้อมูลแบรนด์ (Facebook Page URL และ/หรือ Website URL)

4. รอระบบวิเคราะห์และแสดงผลลัพธ์

## ⚙️ การทำงานของระบบ

### 1. การวิเคราะห์แบรนด์
- ใช้ Facebook Graph API ดึงข้อมูลจาก Facebook Page
- วิเคราะห์ข้อมูลด้วย AI เพื่อระบุ:
  - หมวดหมู่อุตสาหกรรม
  - กลุ่มเป้าหมาย
  - สไตล์เนื้อหา
  - คำสำคัญที่เกี่ยวข้อง

### 2. การค้นหา KOL
- **API TikTok (Private Endpoint)**: ใช้ API ภายในสำหรับค้นหา KOL
- **เกณฑ์การค้นหา**: ใช้หมวดหมู่อุตสาหกรรมและคำสำคัญ
- **การกรองผล**: กรองและจัดอันดับตามความเกี่ยวข้อง

### 3. การจัดอันดับและให้คะแนน
ระบบใช้หลายปัจจัยในการคำนวณคะแนน:

1. **Similarity Score** (50%):
```python
def calculate_similarity_score(brand_keywords, kol_hashtags):
    # คำนวณความเหมือนระหว่าง brand keywords และ hashtags ของ KOL
    # ใช้ TF-IDF และ Cosine Similarity
```

2. **Engagement Score** (30%):
```python
def calculate_engagement_score(engagement, followers):
    # คำนวณ engagement rate ที่ปรับ scale แล้ว
    # พิจารณาจาก likes, comments, shares
```

3. **Growth Score** (20%):
```python
def calculate_growth_score(follower_count, heart_count, earnings):
    # ประเมินการเติบโตจาก followers, hearts และ earnings
    # ใช้ logarithmic scaling
```

### คะแนนรวมสุดท้าย:
```python
def calculate_final_score(sim, eng, growth, weights=(0.5, 0.3, 0.2)):
    # คำนวณคะแนนรวมแบบถ่วงน้ำหนัก
    return weights[0] * sim + weights[1] * eng + weights[2] * growth
```

## 📊 การประเมินค่าจ้างงาน

ระบบประเมินค่าจ้างงานโดยพิจารณาจากหลายปัจจัย:

1. **จำนวนผู้ติดตาม**:
   - Micro (10K-50K): $50-$150
   - Mid-tier (50K-500K): $150-$1000
   - Macro (500K-1M): $1000-$5000
   - Mega (1M+): $5000+

2. **Engagement Rate**:
   - สูงกว่าค่าเฉลี่ย: เพิ่ม 20-50%
   - ต่ำกว่าค่าเฉลี่ย: ลด 20-50%

3. **ปัจจัยอื่นๆ**:
   - ประวัติการทำงานกับแบรนด์
   - คุณภาพเนื้อหา
   - ความเชี่ยวชาญในอุตสาหกรรม

## 📈 การแยกอันดับ

ระบบแยกอันดับ KOL ตามเกณฑ์ต่างๆ:

1. **Overall Ranking**: คะแนนรวมจากทุกปัจจัย
2. **Engagement Ranking**: เรียงตาม engagement rate
3. **Growth Ranking**: เรียงตามอัตราการเติบโต
4. **Category-specific Ranking**: แยกตามหมวดหมู่อุตสาหกรรม

## 📝 Requirements

รายการ dependencies ที่จำเป็น:

```plaintext
streamlit==1.25.0
requests==2.32.0
openai
python-dotenv==1.0.0
numpy==1.26.4
scikit-learn==1.3.2
```

## 🔒 API Security

- TikTok API Endpoint เป็น private endpoint
- ต้องมี API tokens สำหรับ:
  - Facebook Graph API
  - OpenAI API

