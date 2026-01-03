#!/usr/bin/env python3
"""
Quick research script for watermark remover niche
Targets specific subreddits directly to avoid search rate limits
"""

import os
import json
import time
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

from src.api_client import RedditAPIClient
from src.niche_analyzer import NicheAnalyzer

# Known subreddits where watermark removal is discussed
TARGET_SUBREDDITS = [
    "PhotoshopRequest",
    "graphic_design",
    "VideoEditing",
    "editors",
    "Piracy",
    "AdobeIllustrator",
    "photoshop",
    "AfterEffects",
    "Filmmakers",
    "freelance",
    "shutterstock",
    "StockPhotography",
    "ContentCreators",
    "NewTubers",
    "socialmedia"
]

def research_watermark_niche():
    """Research watermark remover niche by analyzing relevant subreddits"""
    
    print("="*60)
    print("🔍 WATERMARK REMOVER NICHE RESEARCH")
    print("="*60)
    
    api = RedditAPIClient()
    analyzer = NicheAnalyzer()
    
    all_insights = {
        'pain_points': [],
        'questions': [],
        'requests': [],
        'solutions': [],
        'beliefs': [],
    }
    
    all_posts = []
    subreddit_data = []
    
    for sub in TARGET_SUBREDDITS:
        print(f"\n📊 Analyzing r/{sub}...")
        
        try:
            # Get top posts
            result = api.get_posts(sub, sort="top", time_filter="year", limit=50)
            
            if 'error' in result:
                print(f"  ⚠️ Skipping: {result.get('error', 'Unknown error')[:50]}")
                time.sleep(2)
                continue
            
            posts = result.get('data', {}).get('children', []) or result.get('posts', [])
            
            if not posts:
                print(f"  No posts found")
                time.sleep(2)
                continue
            
            # Filter for watermark-related posts
            watermark_posts = []
            for post in posts:
                post_data = post.get('data', post)
                title = post_data.get('title', '').lower()
                body = (post_data.get('selftext', '') or '').lower()
                
                # Check if related to watermarks
                keywords = ['watermark', 'remove', 'stock', 'shutterstock', 'getty', 
                           'adobe stock', 'logo removal', 'text removal', 'overlay']
                
                if any(kw in title or kw in body for kw in keywords):
                    watermark_posts.append(post_data)
                    all_posts.append({
                        'subreddit': sub,
                        'title': post_data.get('title', ''),
                        'score': post_data.get('score', 0),
                        'num_comments': post_data.get('num_comments', 0),
                        'url': f"https://reddit.com{post_data.get('permalink', '')}",
                        'selftext': post_data.get('selftext', '')[:500]
                    })
            
            print(f"  Found {len(watermark_posts)} watermark-related posts out of {len(posts)}")
            
            # Analyze posts for insights
            for post in watermark_posts:
                insights = analyzer.analyze_post(post)
                for key in all_insights:
                    if key in insights:
                        all_insights[key].extend(insights[key])
            
            subreddit_data.append({
                'name': sub,
                'watermark_posts': len(watermark_posts),
                'total_posts_checked': len(posts)
            })
            
            time.sleep(2)  # Rate limiting
            
        except Exception as e:
            print(f"  ❌ Error: {str(e)[:50]}")
            time.sleep(2)
    
    # Also search for watermark-specific terms in general
    print("\n📊 Searching for watermark-specific content...")
    
    search_terms = [
        "remove watermark",
        "watermark removal tool",
        "stock photo watermark",
        "shutterstock without watermark"
    ]
    
    for term in search_terms:
        try:
            result = api.search(term, search_type="posts", sort="relevance", limit=25)
            
            if 'error' not in result:
                posts = result.get('data', {}).get('children', []) or result.get('posts', [])
                print(f"  '{term}': Found {len(posts)} posts")
                
                for post in posts:
                    post_data = post.get('data', post)
                    all_posts.append({
                        'subreddit': post_data.get('subreddit', 'unknown'),
                        'title': post_data.get('title', ''),
                        'score': post_data.get('score', 0),
                        'num_comments': post_data.get('num_comments', 0),
                        'url': f"https://reddit.com{post_data.get('permalink', '')}",
                        'selftext': post_data.get('selftext', '')[:500]
                    })
                    
                    insights = analyzer.analyze_post(post_data)
                    for key in all_insights:
                        if key in insights:
                            all_insights[key].extend(insights[key])
            
            time.sleep(3)
        except Exception as e:
            print(f"  ⚠️ Search error: {str(e)[:50]}")
            time.sleep(3)
    
    # Deduplicate
    all_insights['pain_points'] = list(set(all_insights['pain_points']))
    all_insights['questions'] = list(set(all_insights['questions']))
    all_insights['requests'] = list(set(all_insights['requests']))
    all_insights['solutions'] = list(set(all_insights['solutions']))
    all_insights['beliefs'] = list(set(all_insights['beliefs']))
    
    # Sort posts by score
    all_posts.sort(key=lambda x: x.get('score', 0), reverse=True)
    
    # Generate report
    report = {
        'niche': 'watermark remover',
        'timestamp': datetime.now().isoformat(),
        'subreddits_analyzed': subreddit_data,
        'total_posts_found': len(all_posts),
        'top_posts': all_posts[:30],
        'pain_points': all_insights['pain_points'][:30],
        'questions': all_insights['questions'][:30],
        'requests': all_insights['requests'][:20],
        'solutions_mentioned': all_insights['solutions'][:20],
        'beliefs': all_insights['beliefs'][:20],
        'ad_targeting_insights': {
            'primary_audiences': [
                'Graphic designers needing stock photos',
                'Video editors working with stock footage',
                'Content creators on budget',
                'Social media managers',
                'Small business owners creating marketing materials',
                'Freelancers working for clients'
            ],
            'common_frustrations': [
                'Stock photo sites are too expensive',
                'Watermarks ruin preview images',
                'Need quick removal for client work',
                'Looking for alternatives to paid stock',
                'Manual removal takes too long'
            ],
            'messaging_angles': [
                'Save money on stock photos',
                'Quick and easy watermark removal',
                'Professional results in seconds',
                'AI-powered removal technology',
                'No Photoshop skills required'
            ]
        }
    }
    
    # Save report
    os.makedirs('reports', exist_ok=True)
    filename = f"reports/watermark_remover_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(filename, 'w') as f:
        json.dump(report, f, indent=2)
    
    # Print summary
    print("\n" + "="*60)
    print("✅ RESEARCH COMPLETE")
    print("="*60)
    
    print(f"\n📊 Stats:")
    print(f"  - Subreddits checked: {len(subreddit_data)}")
    print(f"  - Posts found: {len(all_posts)}")
    print(f"  - Pain points: {len(all_insights['pain_points'])}")
    print(f"  - Questions: {len(all_insights['questions'])}")
    
    print(f"\n🔥 TOP PAIN POINTS:")
    for p in all_insights['pain_points'][:10]:
        print(f"  • {p[:80]}")
    
    print(f"\n❓ TOP QUESTIONS:")
    for q in all_insights['questions'][:10]:
        print(f"  • {q[:80]}")
    
    print(f"\n🛠️ SOLUTIONS MENTIONED:")
    for s in all_insights['solutions'][:10]:
        print(f"  • {s[:80]}")
    
    print(f"\n📝 TOP POSTS:")
    for post in all_posts[:10]:
        print(f"  [{post['score']}] r/{post['subreddit']}: {post['title'][:60]}")
    
    print(f"\n📁 Full report saved to: {filename}")
    
    return report


if __name__ == "__main__":
    research_watermark_niche()
