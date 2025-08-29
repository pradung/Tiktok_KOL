from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np


def calculate_similarity_score(brand_keywords, kol_hashtags):
    """คำนวณ similarity ระหว่าง brand keyword กับ hashtag influencer"""
    if not brand_keywords or not kol_hashtags:
        return 0.0
    vectorizer = TfidfVectorizer()
    vectors = vectorizer.fit_transform([" ".join(brand_keywords), " ".join(kol_hashtags)])
    return float(cosine_similarity(vectors[0], vectors[1])[0][0])


def calculate_engagement_score(engagement, followers):
    """Engagement Rate ปรับ scale"""
    if followers == 0:
        return 0.0
    rate = engagement.get('total_rate', 0) / 100 if engagement else 0
    return min(rate, 1.0)


def calculate_growth_score(follower_count, heart_count, earnings):
    """ประเมิน growth จาก followers + hearts + earnings"""
    norm_follow = np.log1p(follower_count) / 20  # log scale normalize
    norm_hearts = np.log1p(heart_count) / 25
    norm_earnings = 0
    if earnings:
        avg_price = (earnings.get('min', 0) + earnings.get('max', 0)) / 2
        norm_earnings = np.log1p(avg_price) / 10
    score = (norm_follow + norm_hearts + norm_earnings) / 3
    return min(score, 1.0)


def calculate_final_score(sim, eng, growth, weights=(0.5, 0.3, 0.2)):
    """Final Weighted Score"""
    return weights[0] * sim + weights[1] * eng + weights[2] * growth


