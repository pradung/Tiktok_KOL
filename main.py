
import streamlit as st
import requests
import openai
import json
import os
import re
import pandas as pd
from ML_Score import (
    calculate_similarity_score,
    calculate_engagement_score,
    calculate_growth_score,
    calculate_final_score,
)
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from urllib.parse import quote
from dotenv import load_dotenv
from service import get_page_basic, get_page_with_posts, search_Tiktok_KOL


load_dotenv()
openai.api_key = os.getenv("OPENAI_API_KEY")
openai.api_base = "https://api.opentyphoon.ai/v1"  # type: ignore[attr-defined]


# ✨ Enhanced page config
st.set_page_config(
    page_title="TikTok KOL Finder", 
    layout="wide",
    initial_sidebar_state="expanded",
    page_icon="🎯"
)


# ====== Show KOL Detail (if selected) at the very top ======
def display_single_kol(kol_data: dict, kol_number: int):
    """แสดงข้อมูล KOL รายคนพร้อมกราฟ"""
    analytics = kol_data.get('analytics', {})
    author = analytics.get('author', {})
    # Header card สำหรับ KOL
    st.markdown(f"""
    <div class="kol-card">
        <h3>👤 {author.get('nickname', 'ไม่ระบุชื่อ')}</h3>
        <p><strong>@{author.get('uniqueId', 'N/A')}</strong></p>
        <p>{author.get('signature', 'ไม่มี bio')[:100]}...</p>
        {'<span>✅ Verified Account</span>' if author.get('verified') else ''}
    </div>
    """, unsafe_allow_html=True)
    tiktok_username = author.get('uniqueId', '')
    if tiktok_username:
        tiktok_url = f"https://www.tiktok.com/@{tiktok_username}"
        st.markdown(f"""
        <a href="{tiktok_url}" target="_blank" style="text-decoration: none;">
            <button style="
                background: linear-gradient(45deg, #ff0050, #00f2ea);
                color: white;
                border: none;
                padding: 0.75rem 1.5rem;
                border-radius: 25px;
                font-size: 1rem;
                font-weight: bold;
                cursor: pointer;
                margin: 1rem 0;
                display: inline-flex;
                align-items: center;
                gap: 0.5rem;
                box-shadow: 0 4px 15px rgba(255, 0, 80, 0.3);
                transition: all 0.3s ease;
            " onmouseover="this.style.transform='translateY(-2px)'; this.style.boxShadow='0 6px 20px rgba(255, 0, 80, 0.4)'" 
               onmouseout="this.style.transform='translateY(0)'; this.style.boxShadow='0 4px 15px rgba(255, 0, 80, 0.3)'">
                🎵 ดูโปรไฟล์ TikTok
            </button>
        </a>
        """, unsafe_allow_html=True)
    col1, col2 = st.columns([1, 2])
    with col1:
        if author.get('avatarMedium'):
            st.image(author['avatarMedium'], width=150, caption=f"@{author.get('uniqueId', 'N/A')}")
    with col2:
        col2_1, col2_2, col2_3, col2_4 = st.columns(4)
        with col2_1:
            followers = author.get('followerCount', 0)
            st.metric("👥 Followers", f"{followers:,}")
        with col2_2:
            following = author.get('followingCount', 0)
            st.metric("➕ Following", f"{following:,}")
        with col2_3:
            hearts = author.get('heartCount', 0)
            st.metric("❤️ Hearts", f"{hearts:,}")
        with col2_4:
            videos = author.get('videoCount', 0)
            st.metric("🎬 Videos", f"{videos:,}")
    performance = analytics.get('performance', {})
    engagement = analytics.get('engagement_rates', {})
    if performance or engagement:
        st.markdown("---")
        st.markdown("#### 📊 Performance Analytics")
        col1, col2 = st.columns(2)
        with col1:
            if performance:
                perf_data = {
                    'Metric': ['Views', 'Likes', 'Comments', 'Shares'],
                    'Average': [
                        performance.get('avgViews', 0),
                        performance.get('avgLikes', 0),
                        performance.get('avgComments', 0),
                        performance.get('avgShares', 0)
                    ]
                }
                import plotly.express as px
                fig_perf = px.bar(
                    perf_data, 
                    x='Metric', 
                    y='Average',
                    title='📈 Average Performance per Video',
                    color='Average',
                    color_continuous_scale='Blues'
                )
                fig_perf.update_layout(height=300)
                st.plotly_chart(fig_perf, use_container_width=True)
        with col2:
            if engagement:
                eng_data = {
                    'Type': ['Likes', 'Comments', 'Shares'],
                    'Rate': [
                        engagement.get('likes_rate', 0),
                        engagement.get('comments_rate', 0),
                        engagement.get('shares_rate', 0)
                    ]
                }
                fig_eng = px.pie(
                    eng_data,
                    values='Rate',
                    names='Type',
                    title=f'💫 Engagement Breakdown (Total: {engagement.get("total_rate", 0):.2f}%)'
                )
                fig_eng.update_layout(height=300)
                st.plotly_chart(fig_eng, use_container_width=True)
    earnings = analytics.get('earnings', {})
    if earnings:
        st.markdown("#### 💰 ราคาโฆษณาประมาณ")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("💵 Min Price", f"${earnings.get('min', 0):,.2f}")
        with col2:
            st.metric("💸 Max Price", f"${earnings.get('max', 0):,.2f}")
        with col3:
            avg_price = (earnings.get('min', 0) + earnings.get('max', 0)) / 2
            st.metric("📊 Avg Price", f"${avg_price:,.2f}")
    hashtags = analytics.get('hashtags', [])
    if hashtags:
        st.markdown("#### 🏷️ Hashtags Analysis")
        top_hashtags = hashtags[:10]
        hashtag_data = {
            'Hashtag': [f"#{tag['name']}" for tag in top_hashtags],
            'Count': [tag['count'] for tag in top_hashtags]
        }
        fig_hashtags = px.bar(
            hashtag_data,
            x='Count',
            y='Hashtag',
            orientation='h',
            title='🔥 Top 10 Hashtags Used',
            color='Count',
            color_continuous_scale='Viridis'
        )
        fig_hashtags.update_layout(height=400)
        st.plotly_chart(fig_hashtags, use_container_width=True)
    videos = analytics.get('videos', [])
    if videos:
        st.markdown("#### 🎬 Recent Videos Performance")
        video_data = {
            'Video': [f"Video {i+1}" for i in range(len(videos[:5]))],
            'Views': [video.get('plays', 0) for video in videos[:5]],
            'Likes': [video.get('likes', 0) for video in videos[:5]],
            'Comments': [video.get('comments', 0) for video in videos[:5]],
            'Shares': [video.get('shares', 0) for video in videos[:5]]
        }
        import plotly.graph_objects as go
        fig_videos = go.Figure()
        fig_videos.add_trace(go.Scatter(
            x=video_data['Video'], 
            y=video_data['Views'],
            mode='lines+markers',
            name='Views',
            line=dict(color='blue', width=3)
        ))
        fig_videos.add_trace(go.Scatter(
            x=video_data['Video'], 
            y=video_data['Likes'],
            mode='lines+markers',
            name='Likes',
            line=dict(color='red', width=3)
        ))
        fig_videos.add_trace(go.Scatter(
            x=video_data['Video'], 
            y=video_data['Comments'],
            mode='lines+markers',
            name='Comments',
            line=dict(color='green', width=3)
        ))
        fig_videos.update_layout(
            title='📊 Recent Videos Performance Trend',
            xaxis_title='Videos',
            yaxis_title='Count',
            height=400
        )
        st.plotly_chart(fig_videos, use_container_width=True)
        for idx, video in enumerate(videos[:3]):
            st.markdown(f"##### 🎥 Video {idx+1}: {video.get('desc', 'ไม่มีคำอธิบาย')[:50]}...")
            vcol1, vcol2 = st.columns([1, 2])
            with vcol1:
                if video.get('cover'):
                    st.image(video['cover'], width=200)
            with vcol2:
                st.write(f"**คำอธิบาย:** {video.get('desc', 'ไม่มีคำอธิบาย')}")
                st.write(f"**วันที่โพสต์:** {video.get('create_date', 'N/A')}")
                vcol2_1, vcol2_2, vcol2_3, vcol2_4 = st.columns(4)
                with vcol2_1:
                    st.metric("👁️ Views", f"{video.get('plays', 0):,}")
                with vcol2_2:
                    st.metric("❤️ Likes", f"{video.get('likes', 0):,}")
                with vcol2_3:
                    st.metric("💬 Comments", f"{video.get('comments', 0):,}")
                with vcol2_4:
                    st.metric("🔄 Shares", f"{video.get('shares', 0):,}")
                if video.get('engRate'):
                    st.metric("📊 Engagement Rate", f"{video['engRate']:.2f}%")

if st.session_state.get('show_kol_detail') and st.session_state.get('selected_kol'):
    st.markdown("### 👤 รายละเอียด KOL ที่เลือก")
    if st.button("← กลับไปดูผลลัพธ์ทั้งหมด", key="back_to_results_top"):
        st.session_state['show_kol_detail'] = False
        st.session_state['selected_kol'] = None
        st.rerun()
    display_single_kol(st.session_state['selected_kol'], 1)
    st.stop()
# ==========================================================

# ✨ Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        text-align: center;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 3rem;
        font-weight: bold;
        margin-bottom: 1rem;
    }
    
    .subtitle {
        text-align: center;
        color: #666;
        font-size: 1.2rem;
        margin-bottom: 2rem;
    }
    
    .metric-card {
        color: black;
        background: white;
        padding: 1rem;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        text-align: center;
        border-left: 4px solid #667eea;
    }
    
    .kol-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 15px;
        margin: 1rem 0;
        box-shadow: 0 8px 25px rgba(0,0,0,0.1);
    }
    
    .stats-container {
        background: #f8f9fa;
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
    
    .search-section {
        background: black;
        padding: 2rem;
        border-radius: 15px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.07);
        margin: 2rem 0;
    }
    
    .success-banner {
        background: linear-gradient(90deg, #56ab2f, #a8e6cf);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
        margin: 1rem 0;
    }
    
    .stProgress .st-bo {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
    }
    
    .sidebar .sidebar-content {
        background: linear-gradient(180deg, #667eea 0%, #764ba2 100%);
    }
</style>
""", unsafe_allow_html=True)

# ✨ Beautiful header
st.markdown('<h1 class="main-header">TikTok KOL Finder</h1>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">ค้นหา Influencer ที่เหมาะสมกับแบรนด์ของคุณด้วย AI</p>', unsafe_allow_html=True)

# ✅ Initialize session state
if 'brand_data' not in st.session_state:
    st.session_state['brand_data'] = None
if 'page_data' not in st.session_state:
    st.session_state['page_data'] = None
if 'analysis_complete' not in st.session_state:
    st.session_state['analysis_complete'] = False
if 'kol_results' not in st.session_state:
    st.session_state['kol_results'] = None
if 'selected_kol' not in st.session_state:
    st.session_state['selected_kol'] = None
if 'show_kol_detail' not in st.session_state:
    st.session_state['show_kol_detail'] = False

def extract_json_from_response(text: str) -> dict:
    """Extract JSON from LLM response that might contain markdown code blocks"""
    text = re.sub(r'```json\s*', '', text)
    text = re.sub(r'```\s*', '', text)
    text = text.strip()
    
    json_match = re.search(r'\{.*\}', text, re.DOTALL)
    if json_match:
        json_str = json_match.group()
        return json.loads(json_str)
    else:
        return json.loads(text)

def create_overview_dashboard(all_kol_results: dict):
    """สร้าง Dashboard ภาพรวมของ KOL ที่พบ"""
    if not all_kol_results:
        return
    
    # เตรียมข้อมูลสำหรับกราฟ
    search_terms = []
    kol_counts = []
    total_followers = []
    avg_engagement = []
    
    for search_type, results in all_kol_results.items():
        search_terms.append(f"{search_type}\n({results['search_term']})")
        kol_counts.append(results['count'])
        
        # คำนวณ total followers และ avg engagement
        if results['data']:
            followers = sum([kol.get('analytics', {}).get('author', {}).get('followerCount', 0) 
                           for kol in results['data']])
            total_followers.append(followers)
            
            engagement_rates = [kol.get('analytics', {}).get('engagement_rates', {}).get('total_rate', 0) 
                              for kol in results['data']]
            avg_eng = sum(engagement_rates) / len(engagement_rates) if engagement_rates else 0
            avg_engagement.append(avg_eng)
        else:
            total_followers.append(0)
            avg_engagement.append(0)
    
    # สร้าง subplots
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=('จำนวน KOL ต่อหมวดหมู่', 'Total Followers', 
                       'Average Engagement Rate (%)', 'Followers Distribution'),
        specs=[[{"type": "bar"}, {"type": "bar"}],
               [{"type": "bar"}, {"type": "pie"}]]
    )
    
    # กราห 1: จำนวน KOL
    fig.add_trace(
        go.Bar(x=search_terms, y=kol_counts, name="จำนวน KOL",
               marker_color='rgba(102, 126, 234, 0.8)'),
        row=1, col=1
    )
    
    # กราฟ 2: Total Followers
    fig.add_trace(
        go.Bar(x=search_terms, y=total_followers, name="Total Followers",
               marker_color='rgba(118, 75, 162, 0.8)'),
        row=1, col=2
    )
    
    # กราฟ 3: Engagement Rate
    fig.add_trace(
        go.Bar(x=search_terms, y=avg_engagement, name="Avg Engagement (%)",
               marker_color='rgba(86, 171, 47, 0.8)'),
        row=2, col=1
    )
    
    # กราฟ 4: Pie chart สำหรับ Followers Distribution
    fig.add_trace(
        go.Pie(labels=search_terms, values=total_followers, name="Followers Distribution"),
        row=2, col=2
    )
    
    fig.update_layout(
        height=800,
        showlegend=False,
        title_text="📊 KOL Analytics Dashboard",
        title_x=0.5,
        title_font_size=20
    )
    
    st.plotly_chart(fig, use_container_width=True)

def create_kol_comparison_chart(all_kol_results: dict):
    """สร้างกราฟเปรียบเทียบ KOL แต่ละคน"""
    all_kols = []
    
    # ดึง brand keywords จาก session_state
    brand_keywords = st.session_state.get("brand_data", {}).get("keywords", [])
    
    for search_type, results in all_kol_results.items():
        for kol in results.get('data', []):
            analytics = kol.get('analytics', {})
            author = analytics.get('author', {})
            engagement = analytics.get('engagement_rates', {})
            hashtags = [tag['name'] for tag in analytics.get('hashtags', [])]
            earnings = analytics.get('earnings', {})

            # คำนวณคะแนน
            sim = calculate_similarity_score(brand_keywords, hashtags)
            eng = calculate_engagement_score(engagement, author.get('followerCount', 0))
            growth = calculate_growth_score(
                author.get('followerCount', 0),
                author.get('heartCount', 0),
                earnings,
            )
            final = calculate_final_score(sim, eng, growth)

            all_kols.append({
                'name': author.get('nickname', 'Unknown'),
                'username': author.get('uniqueId', 'unknown'),
                'followers': author.get('followerCount', 0),
                'engagement_rate': engagement.get('total_rate', 0),
                'hearts': author.get('heartCount', 0),
                'videos': author.get('videoCount', 0),
                'category': search_type,
                'final_score': final,
            })
    
    if not all_kols:
        return
    
    df = pd.DataFrame(all_kols)
    
    # กราฟ Scatter: Followers vs Engagement Rate
    fig_scatter = px.scatter(
        df, 
        x='followers', 
        y='engagement_rate',
        size='hearts',
        color='category',
        hover_name='name',
        hover_data=['username', 'videos'],
        title='📈 KOL Performance: Followers vs Engagement Rate',
        labels={
            'followers': 'Number of Followers',
            'engagement_rate': 'Engagement Rate (%)',
            'category': 'Search Category'
        }
    )
    fig_scatter.update_layout(height=500)
    st.plotly_chart(fig_scatter, use_container_width=True)
    
    # กราฟแท่ง: Top 10 KOL by Followers
    top_kols = df.nlargest(10, 'followers')
    fig_bar = px.bar(
        top_kols,
        x='name',
        y='followers',
        color='engagement_rate',
        title='🏆 Top 10 KOL by Followers',
        labels={'followers': 'Followers', 'name': 'KOL Name'},
        color_continuous_scale='Viridis'
    )
    fig_bar.update_xaxes(tickangle=45)
    fig_bar.update_layout(height=500)
    st.plotly_chart(fig_bar, use_container_width=True)


def display_top_rankings(all_kol_results: dict):
    """แสดงอันดับ Top Influencers แบบสวยงาม"""
    all_kols = []
    
    # ดึง brand keywords จาก session_state
    brand_keywords = st.session_state.get("brand_data", {}).get("keywords", [])
    
    for search_type, results in all_kol_results.items():
        for kol in results.get('data', []):
            analytics = kol.get('analytics', {})
            author = analytics.get('author', {})
            engagement = analytics.get('engagement_rates', {})
            hashtags = [tag['name'] for tag in analytics.get('hashtags', [])]
            earnings = analytics.get('earnings', {})

            # คำนวณคะแนน
            sim = calculate_similarity_score(brand_keywords, hashtags)
            eng = calculate_engagement_score(engagement, author.get('followerCount', 0))
            growth = calculate_growth_score(
                author.get('followerCount', 0),
                author.get('heartCount', 0),
                earnings,
            )
            final = calculate_final_score(sim, eng, growth)

            all_kols.append({
                'name': author.get('nickname', 'Unknown'),
                'username': author.get('uniqueId', 'unknown'),
                'followers': author.get('followerCount', 0),
                'engagement_rate': engagement.get('total_rate', 0),
                'hearts': author.get('heartCount', 0),
                'videos': author.get('videoCount', 0),
                'category': search_type,
                'final_score': final,
                'kol_data': kol  # เก็บข้อมูล KOL เต็มเพื่อใช้ในการแสดงรายละเอียด
            })
    
    if not all_kols:
        st.info("ไม่พบข้อมูล KOL สำหรับจัดอันดับ")
        return
    
    df = pd.DataFrame(all_kols)
    
    # แสดง Top 10 โดย Final Score
    if 'final_score' in df.columns:
        top_ranked = df.nlargest(10, 'final_score')
        
        # สร้าง ranking cards แบบสวยงาม
        for idx, (_, row) in enumerate(top_ranked.iterrows(), 1):
            # สีตามอันดับ
            if idx == 1:
                rank_color = "linear-gradient(135deg, #FFD700 0%, #FFA500 100%)"  # ทอง
                rank_icon = "🥇"
            elif idx == 2:
                rank_color = "linear-gradient(135deg, #C0C0C0 0%, #A9A9A9 100%)"  # เงิน
                rank_icon = "🥈"
            elif idx == 3:
                rank_color = "linear-gradient(135deg, #CD7F32 0%, #B8860B 100%)"  # ทองแดง
                rank_icon = "🥉"
            else:
                rank_color = "linear-gradient(135deg, #667eea 0%, #764ba2 100%)"
                rank_icon = f"#{idx}"
            
            # สร้าง card สำหรับแต่ละอันดับ
            st.markdown(f"""
            <div style="
                background: {rank_color}; 
                color: white; 
                padding: 1.5rem; 
                border-radius: 15px; 
                margin: 1rem 0;
                box-shadow: 0 8px 25px rgba(0,0,0,0.1);
                cursor: pointer;
                transition: transform 0.2s;
            " onmouseover="this.style.transform='scale(1.02)'" onmouseout="this.style.transform='scale(1)'">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div style="display: flex; align-items: center; gap: 1rem;">
                        <div style="font-size: 2rem; font-weight: bold;">{rank_icon}</div>
                        <div>
                            <h3 style="margin: 0; font-size: 1.5rem;">{row['name']}</h3>
                            <p style="margin: 0.5rem 0; opacity: 0.9;">@{row['username']}</p>
                            <p style="margin: 0; font-size: 0.9rem;">{row['category']}</p>
                        </div>
                    </div>
                    <div style="text-align: right;">
                        <div style="font-size: 1.2rem; font-weight: bold; margin-bottom: 0.5rem;">
                            Score: {row['final_score']:.3f}
                        </div>
                        <div style="font-size: 0.9rem; opacity: 0.9;">
                            👥 {row['followers']:,} followers<br>
                            💫 {row['engagement_rate']:.1f}% engagement
                        </div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
def display_kol_results(all_kol_results: dict):
    """แสดงผลลัพธ์ KOL แยกตาม search term พร้อมกราฟ"""
    if not all_kol_results:
        st.warning("🚫 ไม่พบผลลัพธ์การค้นหา KOL")
        return
    
    st.markdown("---")
    st.markdown("## 📊 ผลลัพธ์การค้นหา TikTok KOL")
    
    # สรุปภาพรวมด้วย metrics cards
    total_kols = sum([results['count'] for results in all_kol_results.values()])
    total_categories = len(all_kol_results)
    
    # คำนวณ total reach (followers)
    total_reach = 0
    for results in all_kol_results.values():
        for kol in results.get('data', []):
            total_reach += kol.get('analytics', {}).get('author', {}).get('followerCount', 0)
    
    # แสดง overview metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("""
        <div class="metric-card">
            <h3>🎯</h3>
            <h2>{}</h2>
            <p>Total KOLs Found</p>
        </div>
        """.format(total_kols), unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="metric-card">
            <h3>📂</h3>
            <h2>{}</h2>
            <p>Search Categories</p>
        </div>
        """.format(total_categories), unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="metric-card">
            <h3>👥</h3>
            <h2>{:,}</h2>
            <p>Total Reach</p>
        </div>
        """.format(total_reach), unsafe_allow_html=True)
    
    with col4:
        avg_followers = total_reach // total_kols if total_kols > 0 else 0
        st.markdown("""
        <div class="metric-card">
            <h3>📈</h3>
            <h2>{:,}</h2>
            <p>Avg Followers</p>
        </div>
        """.format(avg_followers), unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Dashboard ภาพรวม
    st.markdown("### 📊 Analytics Dashboard")
    create_overview_dashboard(all_kol_results)
    
    # กราฟเปรียบเทียบ KOL
    st.markdown("### 🔍 KOL Performance Analysis")
    create_kol_comparison_chart(all_kol_results)
    
    st.markdown("---")
    
    # แสดงอันดับ Top Influencers
    st.markdown("### 🏆 อันดับ Top Influencers")
    display_top_rankings(all_kol_results)
    
    st.markdown("---")
    
    # แสดงผลแยกตาม search term
    st.markdown("### 👤 รายละเอียด KOL แต่ละหมวดหมู่")
    
    for search_type, results in all_kol_results.items():
        with st.expander(f"🎯 {search_type}: '{results['search_term']}' - พบ **{results['count']}** KOL"):
            if results['data']:
                # สร้าง tabs สำหรับแต่ละ KOL
                kol_tabs = st.tabs([f"KOL {i+1}" for i in range(len(results['data']))])
                
                for idx, kol in enumerate(results['data']):
                    with kol_tabs[idx]:
                        display_single_kol(kol, idx+1)
            else:
                st.info("ไม่พบ KOL สำหรับคำค้นหานี้")

def display_single_kol(kol_data: dict, kol_number: int):
    """แสดงข้อมูล KOL รายคนพร้อมกราฟ"""
    analytics = kol_data.get('analytics', {})
    author = analytics.get('author', {})
    
    # Header card สำหรับ KOL
    st.markdown(f"""
    <div class="kol-card">
        <h3>👤 {author.get('nickname', 'ไม่ระบุชื่อ')}</h3>
        <p><strong>@{author.get('uniqueId', 'N/A')}</strong></p>
        <p>{author.get('signature', 'ไม่มี bio')[:100]}...</p>
        {'<span>✅ Verified Account</span>' if author.get('verified') else ''}
    </div>
    """, unsafe_allow_html=True)
    
    # ปุ่มดูโปรไฟล์ TikTok
    tiktok_username = author.get('uniqueId', '')
    if tiktok_username:
        tiktok_url = f"https://www.tiktok.com/@{tiktok_username}"
        st.markdown(f"""
        <a href="{tiktok_url}" target="_blank" style="text-decoration: none;">
            <button style="
                background: linear-gradient(45deg, #ff0050, #00f2ea);
                color: white;
                border: none;
                padding: 0.75rem 1.5rem;
                border-radius: 25px;
                font-size: 1rem;
                font-weight: bold;
                cursor: pointer;
                margin: 1rem 0;
                display: inline-flex;
                align-items: center;
                gap: 0.5rem;
                box-shadow: 0 4px 15px rgba(255, 0, 80, 0.3);
                transition: all 0.3s ease;
            " onmouseover="this.style.transform='translateY(-2px)'; this.style.boxShadow='0 6px 20px rgba(255, 0, 80, 0.4)'" 
               onmouseout="this.style.transform='translateY(0)'; this.style.boxShadow='0 4px 15px rgba(255, 0, 80, 0.3)'">
                🎵 ดูโปรไฟล์ TikTok
            </button>
        </a>
        """, unsafe_allow_html=True)
    
    # ข้อมูลพื้นฐาน
    col1, col2 = st.columns([1, 2])
    
    with col1:
        if author.get('avatarMedium'):
            st.image(author['avatarMedium'], width=150, caption=f"@{author.get('uniqueId', 'N/A')}")
    
    with col2:
        # สถิติหลัก
        col2_1, col2_2, col2_3, col2_4 = st.columns(4)
        
        with col2_1:
            followers = author.get('followerCount', 0)
            st.metric("👥 Followers", f"{followers:,}")
        
        with col2_2:
            following = author.get('followingCount', 0)
            st.metric("➕ Following", f"{following:,}")
        
        with col2_3:
            hearts = author.get('heartCount', 0)
            st.metric("❤️ Hearts", f"{hearts:,}")
        
        with col2_4:
            videos = author.get('videoCount', 0)
            st.metric("🎬 Videos", f"{videos:,}")
    
    # Performance และ Engagement Analysis
    performance = analytics.get('performance', {})
    engagement = analytics.get('engagement_rates', {})
    
    if performance or engagement:
        st.markdown("---")
        st.markdown("#### 📊 Performance Analytics")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if performance:
                # กราฟแท่งสำหรับ Average Performance
                perf_data = {
                    'Metric': ['Views', 'Likes', 'Comments', 'Shares'],
                    'Average': [
                        performance.get('avgViews', 0),
                        performance.get('avgLikes', 0),
                        performance.get('avgComments', 0),
                        performance.get('avgShares', 0)
                    ]
                }
                
                fig_perf = px.bar(
                    perf_data, 
                    x='Metric', 
                    y='Average',
                    title='📈 Average Performance per Video',
                    color='Average',
                    color_continuous_scale='Blues'
                )
                fig_perf.update_layout(height=300)
                st.plotly_chart(fig_perf, use_container_width=True)
        
        with col2:
            if engagement:
                # กราฟวงกลมสำหรับ Engagement Breakdown
                eng_data = {
                    'Type': ['Likes', 'Comments', 'Shares'],
                    'Rate': [
                        engagement.get('likes_rate', 0),
                        engagement.get('comments_rate', 0),
                        engagement.get('shares_rate', 0)
                    ]
                }
                
                fig_eng = px.pie(
                    eng_data,
                    values='Rate',
                    names='Type',
                    title=f'💫 Engagement Breakdown (Total: {engagement.get("total_rate", 0):.2f}%)'
                )
                fig_eng.update_layout(height=300)
                st.plotly_chart(fig_eng, use_container_width=True)
    
    # ราคาโฆษณาประมาณ
    earnings = analytics.get('earnings', {})
    if earnings:
        st.markdown("#### 💰 ราคาโฆษณาประมาณ")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("💵 Min Price", f"${earnings.get('min', 0):,.2f}")
        with col2:
            st.metric("💸 Max Price", f"${earnings.get('max', 0):,.2f}")
        with col3:
            avg_price = (earnings.get('min', 0) + earnings.get('max', 0)) / 2
            st.metric("📊 Avg Price", f"${avg_price:,.2f}")
    
    # Hashtags Analysis
    hashtags = analytics.get('hashtags', [])
    if hashtags:
        st.markdown("#### 🏷️ Hashtags Analysis")
        
        # กราฟแท่งสำหรับ Top Hashtags
        top_hashtags = hashtags[:10]
        hashtag_data = {
            'Hashtag': [f"#{tag['name']}" for tag in top_hashtags],
            'Count': [tag['count'] for tag in top_hashtags]
        }
        
        fig_hashtags = px.bar(
            hashtag_data,
            x='Count',
            y='Hashtag',
            orientation='h',
            title='🔥 Top 10 Hashtags Used',
            color='Count',
            color_continuous_scale='Viridis'
        )
        fig_hashtags.update_layout(height=400)
        st.plotly_chart(fig_hashtags, use_container_width=True)
    
    # วิดีโอล่าสุด
    videos = analytics.get('videos', [])
    if videos:
        st.markdown("#### 🎬 Recent Videos Performance")
        
        # กราฟเส้นแสดง Performance ของวิดีโอล่าสุด
        video_data = {
            'Video': [f"Video {i+1}" for i in range(len(videos[:5]))],
            'Views': [video.get('plays', 0) for video in videos[:5]],
            'Likes': [video.get('likes', 0) for video in videos[:5]],
            'Comments': [video.get('comments', 0) for video in videos[:5]],
            'Shares': [video.get('shares', 0) for video in videos[:5]]
        }
        
        fig_videos = go.Figure()
        
        fig_videos.add_trace(go.Scatter(
            x=video_data['Video'], 
            y=video_data['Views'],
            mode='lines+markers',
            name='Views',
            line=dict(color='blue', width=3)
        ))
        
        fig_videos.add_trace(go.Scatter(
            x=video_data['Video'], 
            y=video_data['Likes'],
            mode='lines+markers',
            name='Likes',
            line=dict(color='red', width=3)
        ))
        
        fig_videos.add_trace(go.Scatter(
            x=video_data['Video'], 
            y=video_data['Comments'],
            mode='lines+markers',
            name='Comments',
            line=dict(color='green', width=3)
        ))
        
        fig_videos.update_layout(
            title='📊 Recent Videos Performance Trend',
            xaxis_title='Videos',
            yaxis_title='Count',
            height=400
        )
        
        st.plotly_chart(fig_videos, use_container_width=True)
        
        # รายละเอียดวิดีโอ (หลีกเลี่ยงการซ้อน st.expander ด้วยการใช้หัวข้อธรรมดาแทน)
        for idx, video in enumerate(videos[:3]):
            st.markdown(f"##### 🎥 Video {idx+1}: {video.get('desc', 'ไม่มีคำอธิบาย')[:50]}...")
            vcol1, vcol2 = st.columns([1, 2])
            
            with vcol1:
                if video.get('cover'):
                    st.image(video['cover'], width=200)
            
            with vcol2:
                st.write(f"**คำอธิบาย:** {video.get('desc', 'ไม่มีคำอธิบาย')}")
                st.write(f"**วันที่โพสต์:** {video.get('create_date', 'N/A')}")
                
                vcol2_1, vcol2_2, vcol2_3, vcol2_4 = st.columns(4)
                with vcol2_1:
                    st.metric("👁️ Views", f"{video.get('plays', 0):,}")
                with vcol2_2:
                    st.metric("❤️ Likes", f"{video.get('likes', 0):,}")
                with vcol2_3:
                    st.metric("💬 Comments", f"{video.get('comments', 0):,}")
                with vcol2_4:
                    st.metric("🔄 Shares", f"{video.get('shares', 0):,}")
                
                if video.get('engRate'):
                    st.metric("📊 Engagement Rate", f"{video['engRate']:.2f}%")

# ✨ Sidebar สำหรับสถิติและข้อมูล
with st.sidebar:
    st.markdown("### 📊 Dashboard Info")
    
    if st.session_state.get('analysis_complete'):
        st.success("✅ Brand Analysis Complete")
        if st.session_state.get('brand_data'):
            brand_data = st.session_state['brand_data']
            st.info(f"🏷️ Industry: {brand_data.get('industry_category', 'N/A')}")
            st.info(f"🎯 Target: {brand_data.get('target_audience', 'N/A')[:50]}...")
    else:
        st.warning("⏳ Waiting for brand analysis...")
    
    if st.session_state.get('kol_results'):
        total_kols = sum([results['count'] for results in st.session_state['kol_results'].values()])
        st.metric("🎯 Total KOLs Found", total_kols)
        
        # แสดงจำนวนแยกตาม category
        st.markdown("#### 📂 By Category:")
        for search_type, results in st.session_state['kol_results'].items():
            st.write(f"• **{search_type}**: {results['count']} KOLs")
    
    st.markdown("---")
    st.markdown("### 🛠️ Tools")
    st.markdown("• Brand Analysis with AI")
    st.markdown("• TikTok KOL Search")
    st.markdown("• Performance Analytics")
    st.markdown("• Engagement Metrics")

# ✨ Main content area with better styling
st.markdown('<div class="search-section">', unsafe_allow_html=True)

# Form สำหรับใส่ข้อมูลแบรนด์
st.markdown("### 🔍 เริ่มต้นการวิเคราะห์แบรนด์")
st.markdown("กรุณาใส่ข้อมูลแบรนด์เพื่อให้ AI วิเคราะห์และหา TikTok KOL ที่เหมาะสม")

with st.form("brand_input_form", clear_on_submit=False):
    col1, col2 = st.columns(2)
    
    with col1:
        facebook_url = st.text_input(
            "📘 Facebook Page URL", 
            placeholder="https://facebook.com/your-page"
        )
    
    with col2:
        website_url = st.text_input(
            "🌐 Website URL", 
            placeholder="https://your-website.com"
        )
    
    submitted = st.form_submit_button("🚀 วิเคราะห์แบรนด์", type="primary", use_container_width=True)

st.markdown('</div>', unsafe_allow_html=True)

# ขั้นตอนที่ 1: ดึงข้อมูลและวิเคราะห์แบรนด์
if submitted:
    if not facebook_url and not website_url:
        st.error("❌ กรุณาใส่อย่างน้อย 1 URL")
    else:
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        try:
            page_data = {}
            
            if facebook_url:  # กรอก Facebook URL
                status_text.text("🔄 กำลังดึงข้อมูลจาก Facebook...")
                progress_bar.progress(20)
                
                page_basic = get_page_basic(facebook_url)
                
                with st.expander("📘 Facebook Page Basic Info", expanded=False):
                    st.json(page_basic)
                
                status_text.text("📝 กำลังดึงรายละเอียดและโพสต์...")
                progress_bar.progress(40)
                
                page_id = page_basic.get("id")
                page_data = get_page_with_posts(page_id, limit=5)
                st.session_state['page_data'] = page_data
                
                with st.expander("📊 Facebook Page Details + Posts", expanded=False):
                    st.json(page_data)
            else:
                # ถ้าไม่มี Facebook URL
                status_text.text("🌐 ใช้ข้อมูลจาก Website URL อย่างเดียว...")
                progress_bar.progress(40)
                page_data = {}

            # Step 3: AI Analysis
            status_text.text("🤖 กำลังใช้ AI วิเคราะห์แบรนด์...")
            progress_bar.progress(60)
            
            prompt = f"""
                You are an AI assistant. Analyze the brand information below and return ONLY a valid JSON object with the following fields:
                1. industry_category
                2. target_audience
                3. content_style
                4. keywords (list)

                Do NOT include markdown code blocks or any other text. Return ONLY the JSON object.

                Example:
                {{"industry_category": "ความงาม & สกินแคร์", "target_audience": "วัยรุ่นและวัยทำงานที่สนใจผลิตภัณฑ์ออร์แกนิกและรักษ์โลก", "content_style": "ให้ความรู้, เป็นมิตร, โทนธรรมชาติ", "keywords": ["ออร์แกนิก", "สกินแคร์", "รักษ์โลก", "ธรรมชาติ", "ยั่งยืน"]}}

                Input:
                Facebook About: "{page_data.get('about','') if page_data else ''}"
                Facebook Description: "{page_data.get('description','') if page_data else ''}"
                Website Content: "{website_url}"
            """

            response = openai.ChatCompletion.create(  # type: ignore[attr-defined]
                model="typhoon-v2.1-12b-instruct",
                messages=[
                    {
                        "role": "system",
                        "content": "You are an AI assistant to help analyze brands and respond in Thai or the user's language. Always respond with ONLY valid JSON without any markdown formatting."
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=0.6,
                max_tokens=1024,
            )

            progress_bar.progress(80)
            brand_text = response['choices'][0]['message']['content']
            
            status_text.text("🔍 กำลังประมวลผลข้อมูล...")
            
            try:
                brand_data = extract_json_from_response(brand_text)
                st.session_state['brand_data'] = brand_data
                st.session_state['analysis_complete'] = True
                
                progress_bar.progress(100)
                status_text.text("✅ วิเคราะห์แบรนด์เสร็จสิ้น!")
                
                # แสดงผลลัพธ์ในรูปแบบสวยงาม
                st.markdown('<div class="success-banner">', unsafe_allow_html=True)
                st.markdown("### 🎉 Brand Analysis Complete!")
                st.markdown('</div>', unsafe_allow_html=True)
                
                # แสดงผลการวิเคราะห์
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("#### 🏭 Industry Category")
                    st.info(brand_data.get('industry_category', 'N/A'))
                    
                    st.markdown("#### 🎨 Content Style")
                    st.info(brand_data.get('content_style', 'N/A'))
                
                with col2:
                    st.markdown("#### 🎯 Target Audience")
                    st.info(brand_data.get('target_audience', 'N/A'))
                    
                    st.markdown("#### 🏷️ Keywords")
                    keywords = brand_data.get('keywords', [])
                    if keywords:
                        keyword_html = " ".join([f'<span style="background-color:#e1f5fe; color:black;  padding:3px 8px; margin:2px; border-radius:12px; font-size:12px;">#{keyword}</span>' for keyword in keywords[:8]])
                        st.markdown(keyword_html, unsafe_allow_html=True)
            
            except json.JSONDecodeError as e:
                st.error(f"❌ ไม่สามารถแปลง JSON ได้: {e}")
                
                # ลอง clean text มากขึ้น
                cleaned_text = re.sub(r'^[^{]*', '', brand_text)
                cleaned_text = re.sub(r'}[^}]*,', '}', cleaned_text)
                
                try:
                    brand_data = json.loads(cleaned_text)
                    st.session_state['brand_data'] = brand_data
                    st.session_state['analysis_complete'] = True
                    st.success("✅ แปลง JSON สำเร็จหลังจาก clean text!")
                except:
                    st.error("❌ ไม่สามารถแปลง JSON ได้แม้หลัง clean text")
                    st.code(brand_text)
                
        except Exception as e:
            st.error(f"❌ เกิดข้อผิดพลาด: {e}")
            progress_bar.empty()
            status_text.empty()


# ขั้นตอนที่ 2: แสดงปุ่มค้นหา KOL
if st.session_state.get('analysis_complete') and st.session_state.get('brand_data'):
    st.markdown("---")
    
    # แสดง Brand Summary แบบสวยงาม
    st.markdown("### 📋 Brand Summary")
    
    brand_data = st.session_state['brand_data']
    
    # สร้างการ์ดสรุป
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 1.5rem; border-radius: 15px; margin: 1rem 0;">
            <h4>🏢 {brand_data.get('industry_category', 'N/A')}</h4>
            <p><strong>🎯 Target:</strong> {brand_data.get('target_audience', 'N/A')}</p>
            <p><strong>🎨 Style:</strong> {brand_data.get('content_style', 'N/A')}</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("#### 🔍 Ready for KOL Search")
        st.markdown("ข้อมูลแบรนด์พร้อมใช้งาน")
        
        # ปุ่มค้นหา KOL ใหญ่และสวยงาม
        search_kol = st.button(
            "🚀 เริ่มค้นหา TikTok KOL", 
            type="primary", 
            use_container_width=True,
            help="คลิกเพื่อเริ่มค้นหา TikTok KOL ที่เหมาะสมกับแบรนด์ของคุณ"
        )
    
    # การค้นหา KOL
    if search_kol:
        search_progress = st.progress(0)
        search_status = st.empty()
        
        try:
            search_status.text("🔍 กำลังค้นหา TikTok KOL...")
            search_progress.progress(25)
            
            # เรียก API ค้นหา KOL
            kol_results = search_Tiktok_KOL(st.session_state['brand_data'])
            
            search_progress.progress(75)
            search_status.text("📊 กำลังประมวลผลข้อมูล KOL...")
            
            if kol_results:
                search_progress.progress(100)
                search_status.text("✅ ค้นหา KOL เสร็จสิ้น!")
                
                # เก็บผลลัพธ์
                st.session_state['kol_results'] = kol_results
                
                # แสดงผลลัพธ์
                display_kol_results(kol_results)
                
                st.balloons()  # Animation เมื่อสำเร็จ
                
            else:
                st.warning("🔍 ไม่พบ TikTok KOL ที่เหมาะสม กรุณาลองปรับเงื่อนไขการค้นหา")
                
        except Exception as e:
            st.error(f"❌ เกิดข้อผิดพลาดในการค้นหา TikTok KOL: {e}")
            search_progress.empty()
            search_status.empty()

# แสดงผลลัพธ์เก่าถ้ามี
elif st.session_state.get('kol_results'):
    st.markdown("---")
    st.markdown("## 📋 ผลลัพธ์การค้นหาล่าสุด")
    display_kol_results(st.session_state['kol_results'])

# Footer และปุ่มรีเซ็ต
if st.session_state.get('kol_results') or st.session_state.get('analysis_complete'):
    st.markdown("---")
    
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col2:
        if st.button("🔄 เริ่มค้นหาใหม่", type="secondary", use_container_width=True):
            # ลบข้อมูลทั้งหมด
            for key in ['brand_data', 'page_data', 'analysis_complete', 'kol_results', 'selected_kol', 'show_kol_detail']:
                if key in st.session_state:
                    del st.session_state[key]
            st.rerun()

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; padding: 2rem;">
    <p>🚀 <strong>TikTok KOL Finder</strong> - Powered by AI</p>
    <p>ค้นหา Influencer ที่เหมาะสมกับแบรนด์ของคุณด้วยเทคโนโลยี AI ขั้นสูง</p>
</div>
""", unsafe_allow_html=True)