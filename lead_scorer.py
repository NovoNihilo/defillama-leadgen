"""
DefiLlama Lead Scorer v2 - Incremental saving
Automatically scores and prioritizes leads based on website signals
Saves after each lead so you can cancel anytime
"""

import csv
import time
import requests
from bs4 import BeautifulSoup
import re
from urllib.parse import urljoin
import random
import os

class LeadScorer:
    def __init__(self):
        """Initialize the lead scorer with all configuration"""
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        })
        
        # Scoring keywords - weighted by importance
        self.keywords = {
            # Stablecoin specific (HIGH value)
            'stablecoin': 10,
            'usdc': 8,
            'usdt': 8,
            'tether': 7,
            'dai': 7,
            'pyusd': 7,
            'busd': 6,
            'tokenized deposits': 9,
            'digital dollar': 8,
            'stable value': 6,
            'fiat-backed': 7,
            'algorithmic stablecoin': 6,
            
            # GENIUS Act & Regulation (HIGH value)
            'genius act': 15,
            'genius': 8,
            'payment stablecoin': 12,
            'stablecoin regulation': 10,
            'stablecoin legislation': 10,
            'stablecoin issuer': 12,
            'payment stablecoin issuer': 13,
            'reserve requirements': 8,
            'stablecoin framework': 9,
            'regulatory clarity': 7,
            'compliant stablecoin': 8,
            'licensed issuer': 8,
            
            # DeFi/Crypto (MEDIUM-HIGH value)
            'defi': 6,
            'decentralized finance': 6,
            'liquidity': 5,
            'tvl': 7,
            'total value locked': 7,
            'on-chain': 6,
            'blockchain analytics': 7,
            'smart contract': 5,
            'yield': 5,
            'liquidity pool': 6,
            'amm': 5,
            'automated market maker': 5,
            
            # Data/Research (MEDIUM value)
            'crypto research': 6,
            'digital assets research': 7,
            'blockchain data': 6,
            'market data': 4,
            'analytics platform': 5,
            'data api': 6,
            'on-chain metrics': 7,
            'protocol metrics': 6,
            
            # Infrastructure (MEDIUM value)
            'custody': 5,
            'institutional': 4,
            'settlement': 5,
            'tokenization': 6,
            'digital asset infrastructure': 7,
            'rpc': 6,
            'node infrastructure': 6,
            'blockchain infrastructure': 6,
            'api': 4,
            
            # Banking/Financial Services (MEDIUM value)
            'treasury': 5,
            'cash management': 5,
            'payment rails': 6,
            'cross-border': 5,
            'remittance': 5,
            'settlement network': 6,
            
            # Urgency signals (BONUS points)
            'pilot': 3,
            'beta': 3,
            'launching': 4,
            'new product': 3,
            'hiring': 2,
            'partnership': 3,
            'announcing': 3,
            'expanding': 3,
        }
        
        # Pages to check on each domain
        self.pages_to_check = [
            '/',
            '/research',
            '/insights',
            '/products',
            '/solutions',
            '/blog',
            '/news',
            '/about',
            '/technology',
            '/platform',
        ]
    
    def score_lead(self, lead):
        """Score a single lead based on website content"""
        domain = lead['domain']
        base_url = lead['url']
        
        print(f"\n{'='*60}")
        print(f"🔍 Scoring: {lead['company']} ({domain})")
        
        score_data = {
            'keyword_score': 0,
            'urgency_score': 0,
            'data_need_score': 0,
            'infra_need_score': 0,
            'signals_found': [],
            'pages_with_hits': [],
            'contact_email': None,
            'contact_phone': None,
        }
        
        pages_checked = 0
        pages_with_content = 0
        
        # Check multiple pages
        for page_path in self.pages_to_check:
            try:
                url = urljoin(base_url, page_path)
                print(f"  📄 Checking {page_path}...", end="", flush=True)
                
                response = self.session.get(url, timeout=8)
                pages_checked += 1
                
                if response.status_code == 200:
                    pages_with_content += 1
                    content = response.text.lower()
                    soup = BeautifulSoup(response.text, 'html.parser')
                    
                    # Remove script and style elements
                    for script in soup(["script", "style"]):
                        script.decompose()
                    
                    text = soup.get_text(separator=' ', strip=True).lower()
                    
                    # Count keyword matches
                    page_hits = []
                    for keyword, points in self.keywords.items():
                        count = text.count(keyword.lower())
                        if count > 0:
                            score_data['keyword_score'] += points * min(count, 3)
                            page_hits.append(keyword)
                            
                            # Categorize the signal
                            if keyword in ['stablecoin', 'usdc', 'usdt', 'dai', 'pyusd', 'genius act', 'payment stablecoin']:
                                score_data['data_need_score'] += points
                            if keyword in ['rpc', 'node infrastructure', 'custody', 'settlement']:
                                score_data['infra_need_score'] += points
                            if keyword in ['pilot', 'beta', 'launching', 'new product', 'hiring']:
                                score_data['urgency_score'] += points
                    
                    if page_hits:
                        score_data['pages_with_hits'].append(page_path)
                        score_data['signals_found'].extend(page_hits)
                        print(f" ✓ ({len(page_hits)} signals)")
                    else:
                        print(f" -")
                    
                    # Look for contact info
                    if not score_data['contact_email']:
                        emails = re.findall(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', content)
                        emails = [e for e in emails if not any(x in e.lower() for x in ['example', 'test', 'noreply', 'privacy'])]
                        if emails:
                            score_data['contact_email'] = emails[0]
                    
                    if not score_data['contact_phone']:
                        phones = re.findall(r'[\+\(]?[1-9][0-9 .\-\(\)]{8,}[0-9]', content)
                        if phones:
                            score_data['contact_phone'] = phones[0].strip()
                
                else:
                    print(f" ({response.status_code})")
                
                time.sleep(random.uniform(0.5, 1.5))
                
            except requests.exceptions.Timeout:
                print(f" ⏱️  timeout")
            except Exception as e:
                print(f" ⚠️  error")
        
        # Calculate final scores
        score_data['signals_found'] = list(set(score_data['signals_found']))
        
        # ICP fit score (0-10)
        icp_score = self._calculate_icp_score(lead['type'])
        
        # Normalize sub-scores to 0-10 scale
        keyword_max = 200
        score_data['keyword_score'] = min(10, (score_data['keyword_score'] / keyword_max) * 10)
        score_data['data_need_score'] = min(10, score_data['data_need_score'] / 20)
        score_data['infra_need_score'] = min(10, score_data['infra_need_score'] / 20)
        score_data['urgency_score'] = min(10, score_data['urgency_score'] / 10)
        
        # Total score (weighted)
        total_score = (
            icp_score * 3.0 +
            score_data['keyword_score'] * 2.5 +
            score_data['data_need_score'] * 2.0 +
            score_data['urgency_score'] * 1.5 +
            score_data['infra_need_score'] * 1.0
        )
        
        total_score = min(100, (total_score / 10) * 10)
        
        print(f"\n  📊 Scores:")
        print(f"     ICP Fit: {icp_score:.1f}/10")
        print(f"     Keywords: {score_data['keyword_score']:.1f}/10")
        print(f"     Data Need: {score_data['data_need_score']:.1f}/10")
        print(f"     Urgency: {score_data['urgency_score']:.1f}/10")
        print(f"     Infra Need: {score_data['infra_need_score']:.1f}/10")
        print(f"  🎯 TOTAL SCORE: {total_score:.1f}/100")
        
        if score_data['signals_found']:
            print(f"  🏷️  Top signals: {', '.join(score_data['signals_found'][:5])}")
        if score_data['contact_email']:
            print(f"  📧 Email: {score_data['contact_email']}")
        if score_data['contact_phone']:
            print(f"  📞 Phone: {score_data['contact_phone']}")
        
        return {
            'icp_score': round(icp_score, 1),
            'keyword_score': round(score_data['keyword_score'], 1),
            'data_need_score': round(score_data['data_need_score'], 1),
            'urgency_score': round(score_data['urgency_score'], 1),
            'infra_need_score': round(score_data['infra_need_score'], 1),
            'total_score': round(total_score, 1),
            'signals_found': ', '.join(score_data['signals_found'][:10]),
            'pages_with_hits': ', '.join(score_data['pages_with_hits']),
            'contact_email': score_data['contact_email'] or '',
            'contact_phone': score_data['contact_phone'] or '',
            'pages_checked': pages_checked,
            'pages_with_content': pages_with_content,
        }
    
    def _calculate_icp_score(self, company_type):
        """Score based on how well the company type fits ICP"""
        type_scores = {
            'Investment Bank': 10,
            'Custody': 9,
            'Research': 8,
            'Consulting': 7,
            'Fintech': 8,
            'Data Provider': 7,
            'Trading Firm': 6,
            'Asset Manager': 8,
            'Exchange': 7,
            'Infrastructure': 6,
        }
        return type_scores.get(company_type, 5)
    
    def process_leads(self, input_file, output_file):
        """Process all leads from input CSV and save scored results incrementally"""
        print(f"🚀 DefiLlama Lead Scorer v2 (Incremental Save)")
        print("=" * 60)
        
        # Read input leads
        leads = []
        with open(input_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            leads = list(reader)
        
        # Check if output file exists (resume functionality)
        already_scored = set()
        if os.path.exists(output_file):
            print(f"⚠️  Found existing {output_file} - will skip already scored leads")
            with open(output_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                already_scored = {row['domain'] for row in reader}
            print(f"   Already scored: {len(already_scored)} leads")
        
        # Filter to only unscored leads
        leads_to_score = [l for l in leads if l['domain'] not in already_scored]
        
        print(f"\n📋 Total leads: {len(leads)}")
        print(f"📋 Already scored: {len(already_scored)}")
        print(f"📋 To score now: {len(leads_to_score)}")
        print(f"⏱️  Estimated time: {len(leads_to_score) * 0.5:.0f}-{len(leads_to_score) * 1:.0f} minutes")
        print(f"\n{'='*60}")
        
        if not leads_to_score:
            print("\n✅ All leads already scored!")
            self._show_summary(output_file)
            return
        
        # Define CSV fieldnames
        fieldnames = [
            'total_score', 'company', 'domain', 'type',
            'icp_score', 'keyword_score', 'data_need_score', 
            'urgency_score', 'infra_need_score',
            'signals_found', 'pages_with_hits',
            'contact_email', 'contact_phone',
            'url', 'notes', 'pages_checked', 'pages_with_content'
        ]
        
        # Open output file in append mode
        file_mode = 'a' if os.path.exists(output_file) else 'w'
        write_header = not os.path.exists(output_file)
        
        with open(output_file, file_mode, newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            
            # Write header only if new file
            if write_header:
                writer.writeheader()
            
            # Score each lead and save immediately
            for i, lead in enumerate(leads_to_score, 1):
                print(f"\n[{i}/{len(leads_to_score)}]")
                
                try:
                    scores = self.score_lead(lead)
                    
                    # Merge and write immediately
                    scored_lead = {**lead, **scores}
                    writer.writerow(scored_lead)
                    f.flush()
                    
                    print(f"  💾 Saved to CSV")
                    
                except KeyboardInterrupt:
                    print(f"\n\n⚠️  Interrupted! Progress saved to {output_file}")
                    print(f"   Scored {i-1}/{len(leads_to_score)} leads")
                    print(f"   Run again to resume from where you left off")
                    raise
                    
                except Exception as e:
                    print(f"  ❌ Error scoring: {e}")
                    # Save with zero scores
                    scored_lead = {
                        **lead,
                        'icp_score': 0,
                        'keyword_score': 0,
                        'data_need_score': 0,
                        'urgency_score': 0,
                        'infra_need_score': 0,
                        'total_score': 0,
                        'signals_found': '',
                        'pages_with_hits': '',
                        'contact_email': '',
                        'contact_phone': '',
                        'pages_checked': 0,
                        'pages_with_content': 0,
                    }
                    writer.writerow(scored_lead)
                    f.flush()
                
                # Progress update
                if i % 5 == 0:
                    print(f"\n  📈 Progress: {i}/{len(leads_to_score)} completed")
        
        print(f"\n{'='*60}")
        print(f"✅ Completed scoring {len(leads_to_score)} leads!")
        print(f"💾 Results saved to: {output_file}")
        
        # Sort and show top 10
        self._show_summary(output_file)
    
    def _show_summary(self, output_file):
        """Read the output file and show summary"""
        with open(output_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            scored_leads = list(reader)
        
        # Sort by score
        scored_leads.sort(key=lambda x: float(x['total_score']), reverse=True)
        
        print(f"\n🏆 TOP 10 LEADS TO CALL FIRST:")
        print("="*60)
        for i, lead in enumerate(scored_leads[:10], 1):
            score = float(lead['total_score'])
            print(f"{i:2d}. [{score:5.1f}] {lead['company']:30s} ({lead['type']})")
            if lead['signals_found']:
                signals = lead['signals_found'].split(', ')[:3]
                print(f"     Signals: {', '.join(signals)}")
        
        # Summary stats
        scores = [float(l['total_score']) for l in scored_leads]
        print(f"\n📊 SUMMARY:")
        print(f"   Total leads: {len(scored_leads)}")
        print(f"   Average score: {sum(scores) / len(scores):.1f}")
        print(f"   Leads with 70+ score: {sum(1 for s in scores if s >= 70)}")
        print(f"   Leads with 50+ score: {sum(1 for s in scores if s >= 50)}")
        with_contact = sum(1 for l in scored_leads if l['contact_email'] or l['contact_phone'])
        print(f"   Leads with contact info: {with_contact}")

def main():
    scorer = LeadScorer()
    scorer.process_leads('companies_seed_manual.csv', 'leads_scored_final.csv')

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Exiting gracefully. Your progress is saved!")