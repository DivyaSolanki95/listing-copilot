# Listing Copilot: AI for India's small sellers

**India's small sellers already write product details, but in messy text that marketplaces can't use, so buyers see generic names instead. I measured this on 158 real listings across 3 marketplaces, built a GenAI tool that fixes it, and evaluated it on 40 real listings.**

`Product discovery` · `GenAI prototyping` · `Prompt design` · `AI evaluation` · `PRD` · `Python`

**[▶ Open the public demo](https://divyasolanki95.github.io/listing-copilot/tool/)**

## Results in one table

| | |
|---|---|
| Problem | Unbranded long-tail listings carry **0.22** product details per title vs **1.5–2.7** for brand-run catalogs; **81%** carry none |
| Tool | Photo + Hindi/Hinglish voice note, or a messy existing listing → clean listings for marketplaces, Instagram and WhatsApp |
| Evaluation (40 real listings) | Seller details surfaced **3% → 89%** · details per title **0.15 → 3.42** · **0 invented facts** · **10 return risks flagged** |
| Buyer impact | For 40 Hinglish/voice-style searches, only **10%** of matching products show the searched detail on their card |

## 1. The problem

| Platform | Seller type | Listings | Product details per title | Titles with zero detail |
|---|---|---|---|---|
| Ajio | Brand-run catalog | 40 | 2.72 | 0% |
| Nykaa | Brand-run catalog | 20 | 1.55 | 30% |
| Meesho | Branded (eye makeup) | 20 | 1.50 | 50% |
| Meesho | **Unbranded long-tail** | 78 | **0.22** | **81%** |

On Meesho, 85% of product cards show templated names ("Sizzling Fancy Rings", "Ethnic Men Ethnic Jackets"), while the seller's own text holds 5x more detail (2.48 vs 0.48 attributes). That text can't be shown as-is: 22% contains typos (*fingur, cottan, desinger*) and some is keyword-stuffed. **The fix is to structure seller text, not to display it.**

Context: Amazon, Flipkart and Meesho are all shifting AI investment to seller tools, and 44% of Indian online sellers use no AI tools ([Inc42, Aug 2026](https://inc42.com/features/amazon-flipkart-meeshos-ai-focus-shifts-to-seller-side-stacks/)).

## 2. The tool

**[Open the public demo](https://divyasolanki95.github.io/listing-copilot/tool/)**: the built-in example plus all 40 real before/after results. Live generation calls an LLM (Claude). Source: `tool/index.html`.

- **Modes:** new product (photos + typed or spoken note) or fix an existing listing (diagnoses typos, stuffing, missing details, misleading claims).
- **Outputs:** short title for product cards and voice (≤ 60 chars), full search title, bullets, description, attributes, keywords, Instagram caption, WhatsApp message, quality score.
- **Safety:** never invent facts; ask up to 4 follow-up questions in Hinglish; flag rejection and return risks.
- **User testing built in:** time-to-listing, task success, rating and willingness to pay per session.

## 3. Evaluation (40 real Meesho listings)

| Metric | Card today | Listing Copilot |
|---|---|---|
| Product details per title | 0.15 | 3.42 |
| Seller-written details surfaced | 3% | 89% |
| Titles naming the colour | 0 / 40 | 14 / 40 |
| Invented facts (automatic check) | | 0 |
| Problems flagged | | 10 / 40 |

| Card today | Listing Copilot | Flag |
|---|---|---|
| Classy Men Ethnic Jackets | Brown Sleeveless Nehru Jacket for Wedding & Festive Wear | |
| Shimmering Chunky Rings | Gold Plated Pink Stone Butterfly Stackable Rings - Set of 8 | |
| Allure Graceful Rings | Gold Plated Adjustable Free Size Rings - Combo of 4 | "Diamond" claim should say imitation/AD |
| Premium Collection Mascara | 4-in-1 Makeup Combo: Red Matte Lipstick, Waterproof Eyeliner, Mascara, Black Eyebrow Pencil | Wrong category |

## 4. Buyer impact

| Category | Searches | Matching products | Detail visible on card |
|---|---|---|---|
| Kurtis | 10 | 22 | 0% |
| Sarees | 10 | 19 | 0% |
| Men's ethnic jackets | 8 | 16 | 0% |
| Rings | 7 | 22 | 0% |
| Eye makeup (branded) | 5 | 21 | 48% |

14 of the 40 searches are Hinglish (*dil wali ring, shaadi ke liye jacket*); their words appear on 0 cards. Meesho's voice assistant Vaani reported 22% higher conversion in its first phase ([YourStory](https://yourstory.com/2026/03/meesho-launches-ai-shopping-assistant-vaani)). Voice and AI assistants need product details to work with.

## 5. Product plan

- **Goal:** listings complete and accurate on first submission.
- **Primary metric:** first-time approval rate. **Guardrail:** "not as described" returns.
- **Experiment:** A/B test with new sellers, starting in kurtis, sarees, jackets and rings.
- **v2:** regional languages, attributes from photos alone, pre-submission quality score.

## Method & limitations

- Listings: first ~20 products of public category pages, collected 19 Dec 2026 (Meesho 98, Ajio 40, Nykaa 20). Only pages that allow automated access were used; Amazon and Flipkart block it.
- ~150-term attribute dictionary applied identically to all titles (`analysis/lexicon.py`).
- Copilot titles follow the tool's rules (only facts in the source text); an automatic check found no attribute absent from the source; titles were also reviewed by hand.
- Buyer searches are a test set I wrote, not search logs; "visible" means on the card title, not the internal search index.
- Small samples show patterns, not exact rates.

## Reproduce

```bash
pip install pandas
cd analysis
python 00_meesho_audit.py        # Meesho audit (templated titles, details lost, typos)
python 01_cross_platform.py      # Meesho vs Ajio vs Nykaa
python 02_copilot_eval.py        # 40-listing evaluation
python 03_buyer_search_test.py   # Hinglish/voice search test
```

*Independent student project. Not affiliated with any marketplace mentioned.*
