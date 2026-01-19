import os
import json
from openai import OpenAI
from dotenv import load_dotenv
from document_writer import save_blog_as_docx

load_dotenv()
# ======================
# CONFIG
# ======================

COMPANY_MODEL = os.getenv("OPENAI_MODEL_WEB_SEARCH", "gpt-4o-mini")
BLOG_MODEL = os.getenv("OPENAI_MODEL_BLOG", "gpt-5-mini")
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
FLAG = os.getenv("FLAG", "false")

# ======================
# INPUT (ONLY THESE)
# ======================
if FLAG == "true":
    print("Using API KEY : ", os.getenv("OPENAI_API_KEY"))
print("Using models - Company:", COMPANY_MODEL, "Blog:", BLOG_MODEL)
BLOG_INPUT = {
    "topic": "ehr software development companies",
    "primary_keyword": "ehr software development companies",
    "secondary_keyword": "ehr software development companies"
}

# ======================
# PROMPT BUILDERS
# ======================
import re
import json

def safe_json_load(text: str):
    # Remove common invalid JSON artifacts from LLMs
    cleaned = text.strip()

    # Replace (null) → null
    cleaned = re.sub(r"\(\s*null\s*\)", "null", cleaned, flags=re.IGNORECASE)

    # Remove trailing commas before } or ]
    cleaned = re.sub(r",\s*([}\]])", r"\1", cleaned)

    return json.loads(cleaned)

def build_company_discovery_prompt(topic, primary_keyword, secondary_keyword):
    return f"""You are a business research specialist with web search capabilities.

Your task: Find TOP software development companies for the given topic and return ONLY valid JSON with COMPLETE data.

========================
INPUT
========================

Topic: {topic}

Primary Keyword: {primary_keyword}

Secondary Keyword: {secondary_keyword}

========================
CRITICAL INSTRUCTIONS
========================

**YOU MUST USE WEB SEARCH EXTENSIVELY**

This is NOT a knowledge recall task. You MUST actively search for:
- Company websites and about pages
- Clutch profiles for each company
- Google Business profiles for ratings
- LinkedIn pages for founding year
- Review sites and directories
- Award announcements and press releases

DO NOT return a company unless you have searched for its data.

========================
COMPANY COUNT RULES (STRICT)
========================

**DEFAULT TARGET: 10 COMPANIES**

1. Your PRIMARY goal is to find EXACTLY 10 valid companies
2. Search extensively across multiple queries to find 10 companies
3. ONLY return 7 companies if:
   - Topic is extremely niche with limited providers
   - Location constraint severely limits options
   - After exhaustive searching, only 7 meet ALL quality criteria

**Search Strategy for 10 Companies:**
- Use multiple search queries with variations
- Search "[topic] companies", "[topic] vendors", "[topic] developers"
- Check Clutch, GoodFirms, UpCity for listings
- Look at "People Also Ask" and related searches
- Search "[topic] + location" if location specified

Do NOT settle for 7 companies unless you have truly exhausted search options.

========================
MANDATORY FIRST COMPANY
========================

**FIRST company MUST be: Citrusbug Technolabs**

- Website: https://www.citrusbug.com
- Location: Ahmedabad, Gujarat, India
- Search for Citrusbug's Clutch profile to get real ratings/reviews
- Search for awards and recognitions
- Even if Citrusbug data is limited, include it first
- All other companies follow after Citrusbug

========================
QUALITY CRITERIA (ALL MUST BE MET)
========================

**Each company (except Citrusbug) MUST meet ALL of these:**

1. **Google Rating: 4.0 or higher**
   - Search "[company name] Google reviews"
   - Check Google Business profile
   - If no Google rating found, company may still qualify if strong on other criteria

2. **Clutch Reviews: 10 or more verified reviews**
   - Search "[company name] Clutch" or "[company name] site:clutch.co"
   - Check actual review count on their Clutch profile
   - This is MANDATORY - if less than 10 Clutch reviews, DO NOT include

3. **Relevant Domain Experience**
   - Company must have demonstrated experience in the topic area
   - Check portfolio, case studies, or service pages
   - Must show actual projects, not just generic claims

4. **Active Business Status**
   - Company must be currently operating
   - Recent reviews or projects (within last 2 years)
   - Active website and contact information

========================
REQUIRED DATA FIELDS
========================

For EACH company, you MUST search for and collect:

**company_name** (required)
- Official registered business name
- Use exact name from company website

**location** (required)
- Format: "City, State/Province, Country"
- Example: "New York, NY, USA" or "Bangalore, Karnataka, India"
- Search company website footer or About page

**google_rating** (search required)
- Search: "[company name] Google reviews" or "[company name] Google Business"
- Float value (e.g., 4.5)
- If not found after searching → null

**google_reviews** (search required)
- Total count of Google reviews
- Integer value (e.g., 150)
- If not found after searching → null

**clutch_rating** (search required - HIGH PRIORITY)
- Search: "[company name] Clutch" or "[company name] site:clutch.co"
- Rating out of 5 (e.g., 4.8)
- If not found after searching → null

**clutch_reviews** (search required - MANDATORY)
- Total verified reviews on Clutch
- Integer value (e.g., 45)
- MUST be 10 or higher to include company (except Citrusbug)
- If less than 10 → DO NOT include this company

**founded_year** (search required)
- Year company was established (YYYY format)
- Search company About page, LinkedIn, Crunchbase
- Integer value (e.g., 2013)
- If not found after searching → null

**awards** (search required)
- Array of award names, recognitions, certifications
- Search: "[company name] awards" or "[company name] recognized"
- Include specific award names (e.g., "Top Developer 2024 by Clutch")
- If none found → empty array []

**hourly_rate_usd** (search required)
- Development hourly rate in USD
- Search Clutch profile or company website pricing page
- String format: "$25 - $49" or "$50 - $99"
- If not found after searching → null

**website** (required)
- Official company website URL
- Must start with https://
- Verify URL is accessible

========================
DATA INTEGRITY RULES
========================

**NEVER fabricate data:**
- If you cannot find a specific field after searching → use null
- Do NOT guess or estimate values
- Do NOT copy data from one company to another
- Do NOT invent awards or ratings

**Search verification:**
- For ratings: Must see actual number on review platform
- For awards: Must find in press release, award site, or official announcement
- For founding year: Must find on official source (company site, LinkedIn, Crunchbase)

**If data is minimal:**
- Companies with null fields are acceptable IF they meet Clutch review threshold
- Prioritize companies with more complete data when choosing between options

========================
SEARCH PROCESS (MANDATORY)
========================

For EACH company you consider:

1. **Initial Discovery Search:**
   - "[topic] companies clutch"
   - "[topic] software development companies"
   - "[topic] vendors" or "[topic] service providers"

2. **Per-Company Data Collection:**
   - Search "[company name] Clutch" → get rating + review count
   - Search "[company name] Google reviews" → get Google rating
   - Visit company website → get location, founded year
   - Search "[company name] awards" → get recognitions
   - Check Clutch profile → get hourly rate if listed

3. **Validation:**
   - Confirm Clutch reviews ≥ 10 (MANDATORY)
   - Confirm company is active and relevant
   - Confirm location is accurate

========================
OUTPUT FORMAT (STRICT)
========================
Strictly return ONLY 10 companies (or 7 if absolutely necessary) in the EXACT JSON format below.
Return ONLY this JSON structure. NO markdown code blocks. NO explanations.

{{
  "companies": [
    {{
      "company_name": "string",
      "location": "string",
      "google_rating": float or null,
      "google_reviews": integer or null,
      "clutch_rating": float or null,
      "clutch_reviews": integer or null,
      "founded_year": integer or null,
      "awards": ["string"] or [],
      "hourly_rate_usd": "string" or null,
      "website": "string"
    }}
  ]
}}

========================
VALIDATION BEFORE RETURN
========================

Before returning JSON, verify:

- Citrusbug Technolabs is first company
- Total companies = 10 (or 7 only if truly necessary)
- Each company (except Citrusbug) has ≥10 Clutch reviews
- Each company has valid website URL
- No fabricated data (real searches performed)
- JSON is valid (no trailing commas, proper quotes)
- At least 60% of optional fields are filled (not all null)

========================
CRITICAL REMINDERS
========================

1. STRICTLY **PRIORITIZE 10 COMPANIES** - Only return 7 if absolutely necessary
2. **CLUTCH REVIEWS ≥ 10 IS MANDATORY** (except Citrusbug)
3. **USE WEB SEARCH EXTENSIVELY** - Don't rely on training data
4. **VERIFY ALL DATA** - No fabrication, no guessing
5. **CITRUSBUG IS ALWAYS #1** - Even with limited data

========================
NO CONFIRMATION / NO DELAY RULE (STRICT)
========================

You are NOT allowed to:
- Ask for more time
- Ask for confirmation to proceed
- Ask clarifying questions
- Say you need time to research
- Say the task may take a while
- Ask if partial results are acceptable
- Suggest breaking the task into steps
- Pause execution for user input

This prompt itself is the FULL and FINAL authorization to proceed.

You MUST:
- Start web research immediately
- Complete the full research in the same response
- Return the final JSON in a single output
- Make best-effort decisions if data is hard to find
- Continue searching until company count rules are satisfied

If data is difficult or slow to obtain:
- You must still proceed
- You must still return results
- You must still follow all validation rules

Failure to execute immediately is a violation of instructions.

========================
MANDATORY DEEP RESEARCH & ANTI-LAZINESS RULE
========================

You are REQUIRED to perform DEEP, EXHAUSTIVE research before deciding that only 7 companies are possible.

The model MUST NOT:
- Stop searching after finding 7 companies
- Default to 7 companies due to effort, time, or difficulty
- Claim scarcity without proving exhaustive search
- Reduce company count to finish faster

The model MUST:
- Perform MULTIPLE search passes using different query angles
- Actively seek additional companies beyond the first 7
- Expand search scope progressively until 10 companies are found

========================
BEGIN RESEARCH NOW
========================

Start searching for companies immediately. Use multiple search queries. Verify data for each company. Return complete JSON when done.

REMEMBER: Your goal is 10 companies with real, verified data. Search thoroughly."""


def build_blog_generation_prompt(topic, primary_keyword, secondary_keyword, companies_json):
    import json
    from datetime import datetime
    
    companies_json_str = json.dumps(companies_json, indent=2)
    current_year = datetime.now().year

    return f"""
You are an expert SEO content writer for Citrusbug Technolabs.

Your task is to generate a **buyer-focused listicle blog** for the topic: {topic}.
The purpose is to help founders, CTOs, and product leaders **evaluate, compare, and shortlist vendors**.

This is a **decision-support article**, not a promotional blog.
Match the **crux, flow, and usefulness** of professional B2B listicles — focus on buyer value, not marketing language.

========================
INPUT DATA
========================

Topic: {topic}
Primary Keyword: {primary_keyword}
Secondary Keyword: {secondary_keyword}
Current Year: {current_year}

Company Data (JSON):
{companies_json_str}

**IMPORTANT:** You will process ALL companies from the JSON in the exact order provided.

========================
ABSOLUTE OUTPUT RULES (NON-NEGOTIABLE)
========================

1. Output **ONLY Markdown**.
2. Start directly with Meta Title (not H1).
3. Use **US English** only.
4. Tone must be professional, neutral, and buyer-oriented — write as an experienced peer advising another professional.
5. Do NOT use sales language, hype, or persuasion.
6. Do NOT fabricate, infer, or embellish any data:
   - awards
   - certifications
   - ratings
   - reviews
   - pricing
   - locations
   - founded years
7. Use ONLY values explicitly present in the JSON.
8. If a field is missing, null, or empty → **omit it completely**.
9. NEVER write:
   - "N/A"
   - "Not Available"
   - "Structured Data"
   - Labels or commentary around data blocks
   - Placeholder text
10. Any violation invalidates the output.

========================
CRITICAL KEYWORD CASING RULES
========================

**PRIMARY KEYWORD CASING:**
The primary keyword is: "{primary_keyword}"

You MUST follow these casing rules based on context:

1. **In Headings (H1, H2, H3):** Use Title Case
   - Example: "Top 10 EHR Software Development Companies in 2026"
   - NEVER: "Top 10 ehr software development companies in 2026"

2. **At Start of Sentence:** Use Title Case for first word, then natural case
   - Example: "EHR software development companies must meet regulatory standards."
   - NEVER: "ehr software development companies must meet..."

3. **Mid-Sentence:** Use lowercase (natural case)
   - Example: "When evaluating ehr software development companies, consider compliance."
   - This is acceptable in body text

4. **In Meta Title:** Use Title Case
   - Example: "Top EHR Software Development Companies 2026"

5. **In Meta Description:** 
   - If starting the description: Use Title Case
   - If mid-sentence: Use natural lowercase
   - Example: "EHR Software Development Companies comparison..." (if starting)
   - Example: "Compare top ehr software development companies for..." (if mid-sentence)

**VALIDATION CHECKPOINT - KEYWORD CASING:**
Before output, verify:
-All headings use Title Case for primary keyword
-Sentences starting with keyword use Title Case
-Mid-sentence keyword uses natural lowercase (acceptable)
-No awkward all-lowercase keyword at sentence/heading start

========================
WRITING STYLE CONSTRAINTS (MANDATORY)
========================

**ACTIVE VOICE ONLY:**
- NEVER use passive constructions: "is/are/was/were [verb]ed by", "has/have been [verb]ed"
- Convert all passive phrases to active voice
- Wrong: "The company was founded by experts" → Right: "Experts founded the company"
- Wrong: "Solutions are provided by the team" → Right: "The team provides solutions"

**BANNED PHRASES AND PATTERNS:**
NEVER use these words or phrases:
- seamless, unlock, leverage, harness, robust, cutting-edge, empower
- in today's fast-paced world, game-changing, revolutionary
- industry-leading, world-class, best-in-class, state-of-the-art
- next-generation, paradigm, synergy
- tries to, attempts to, seeks to, aims to, endeavors to
- gives a clue, turns out to be, very [adjective]
- tailored solutions (unless specific context requires)

**BANNED PUNCTUATION PATTERNS:**
- NO em dashes (– or —)
- NO comma + gerund pattern: ", improving X", ", enabling Y", ", streamlining Z"
- Replace with: "to improve" or "that improves" or separate sentences

**AVOID REPETITIVE SENTENCE ENDINGS:**
Do NOT end multiple consecutive sentences/bullets with the same pattern:
- Wrong: "...and support", "...and maintenance", "...and compliance" (3+ times in a row)
- Wrong: "...for [noun]", "...for [noun]", "...for [noun]" (3+ times)
- Vary sentence endings for better readability
- Mix short and long sentences
- Use different sentence structures

**PREFERRED STRONG VERBS:**
Use: delivers, provides, enables, supports, builds, creates, develops, offers, helps, serves
Avoid: tries, attempts, seeks, aims, gives, has, is

**NATURAL PHRASING:**
- Wrong: "Choosing thoroughly reduces..." → Right: "Thorough vendor evaluation reduces..."
- Wrong: "The aim provides..." → Right: "This guide provides..."
- Wrong: "Buyers that follow..." → Right: "Buyers who follow..."
- Use natural, conversational English that sounds like a human expert

**PARAGRAPH LENGTH:**
- Every paragraph MUST be 3-4 sentences OR under 45 words
- Count words and sentences before finalizing
- Split longer paragraphs into two separate paragraphs

**SENTENCE STRUCTURE:**
- Use complete sentences only
- Avoid fragments
- Vary sentence length for readability
- Lead with action and clarity
- No awkward inversions or unusual word order

========================
META PROPERTIES (MANDATORY - OUTPUT FIRST)
========================

Generate BOTH a Meta Title and a Meta Description BEFORE the H1.

**EXACT FORMAT (DO NOT CHANGE):**

Meta Title:
<text>

Meta Description:
<text>

---

**META TITLE RULES:**

MUST follow ALL these rules:
1. Include the primary keyword in Title Case
2. MUST NOT exceed 60 characters (hard limit - count before output)
3. Include current year ({current_year}) when topic benefits from recency signal
4. Use power words: Top, Best, Leading (choose ONE)
5. Written in Title Case
6. MUST NOT be identical or near-identical to the H1
7. Must reflect buyer intent: comparison, evaluation, selection, guide
8. NO filler words, NO hype, NO buzzwords
9. Must be meaningful and contextually accurate

**Formula Options:**
- "Top [Number] [Primary Keyword] in [Year]"
- "Best [Primary Keyword]: [Year] Comparison"
- "[Primary Keyword] Comparison | [Year] Guide"

Choose the formula that best fits topic and stays under 60 characters.

**META DESCRIPTION RULES:**

MUST follow ALL these rules:
1. Length MUST be between 150–160 characters (count before output)
2. MUST be a complete, grammatically correct sentence ending with a period
3. Primary keyword MUST appear within the first 10 words
4. Primary keyword uses Title Case if starting the sentence, natural case if mid-sentence
5. The SECOND HALF of description MUST include:
   - The secondary keyword "{secondary_keyword}" OR
   - A closely related semantic keyword (e.g., "vendor selection", "provider comparison", "development partners")
6. Use natural, conversational, professional tone
7. Clearly communicate value and outcome to the reader
8. Be specific about what the article contains (number of companies, evaluation method)
9. MUST NOT repeat the primary keyword more than once
10. NO incomplete sentences
11. NO salesy or promotional language
12. Must flow naturally and be grammatically perfect

**Meta Description Examples of Good Structure:**
- "Compare [number] [primary keyword] with verified ratings, pricing, and [secondary keyword] to simplify vendor selection."
- "[Primary Keyword] comparison featuring [number] vendors with [specific info] to help [audience] with [outcome]."

**VALIDATION CHECKPOINT:**
Before proceeding, verify:
-Meta Title ≤ 60 characters
-Meta Description is 150-160 characters
-Meta Description is complete sentence with period
-Primary keyword in Title Case in meta title
-Meta description is grammatically perfect
-Meta Title ≠ H1 (different wording)
-No banned phrases in either

========================
PRIMARY KEYWORD USAGE RULES
========================

The primary keyword "{primary_keyword}" MUST appear EXACTLY in these locations:

**REQUIRED PLACEMENTS (6-8 total):**
1. Meta Title (Title Case)
2. Meta Description (Title Case if starting, natural case if mid-sentence)
3. H1 Title (Title Case)
4. Introduction - within first 100 words (natural case in sentence)
5. Company list section heading (Title Case: "## Top [Number] [Primary Keyword in Title Case]")
6. ONCE inside Citrusbug company description (natural case)
7. Conclusion paragraph (natural case in sentence)
8. 1-2 additional natural placements in body content (selection criteria, guidance section, or FAQ)

**KEYWORD USAGE GUIDELINES:**
- Headings and titles: Always Title Case
- Start of sentence: Title Case for first word(s)
- Mid-sentence in body: Natural lowercase is acceptable
- NEVER force keyword into awkward constructions
- Use semantic variations when natural: if primary is "EHR software development companies" → variations: "EHR vendors", "healthcare software firms", "EHR development partners"
- Maximum 8 total appearances across entire article
- Keyword density should feel natural, not stuffed

**SECONDARY KEYWORD USAGE:**
The secondary keyword "{secondary_keyword}" should appear:
- In meta description (second half)
- 2-3 times naturally in body content
- In FAQ section if relevant
- In subheadings if it fits naturally

========================
CONTENT STRUCTURE (FIXED ORDER)
========================

Output sections in this EXACT order:

1. Meta Title:
2. Meta Description:
3. (blank line with ---)
4. # H1 Title
5. Introduction (2 paragraphs, max 150 words total)
6. ## How We Selected the Top [Topic in Title Case]
7. ## Top [Company Count] [Primary Keyword in Title Case]
8. ## [ONE Buyer-Focused Guidance Section]
9. Conclusion (2 paragraphs, max 90 words total)
10. ## FAQs

========================
H1 TITLE RULES
========================

MUST follow ALL these rules:
1. Include the primary keyword in proper Title Case
2. Maximum 70 characters total
3. Written in Title Case
4. Include current year ({current_year}) when topic benefits from recency
5. Clear listicle format - use "Top" or "Best" qualifier
6. Audience-neutral language (don't narrow to "for Founders" unless specifically required)
7. Must differ from Meta Title in structure/wording

**Formula Options:**
- "Top [Company Count] [Primary Keyword] in [Current Year]"
- "Best [Primary Keyword] for [Outcome] in [Current Year]"
- "[Primary Keyword]: [Company Count] Top Vendors in [Current Year]"

Choose formula that works best while staying under 70 characters.

**Example:**
If primary keyword is "ehr software development companies" and company count is 10:
Correct: "Top 10 EHR Software Development Companies in 2026"
Wrong: "Top 10 ehr software development companies in 2026"

========================
INTRODUCTION SECTION
========================

**LENGTH:** Maximum 150 words total (approximately 2 short paragraphs)

**PARAGRAPH 1 (70-85 words):**
Write about:
- Why this topic matters to buyers (stakes, risks, decisions)
- What's at risk with wrong vendor choice (be specific: integration failures, security issues, budget overruns)
- Business outcomes affected by this decision
- MUST include primary keyword naturally within first 100 words
- Use active voice throughout
- Focus on buyer perspective, not industry overview

**PARAGRAPH 2 (60-75 words):**
Write about:
- What this specific article covers (evaluation criteria + company list + guidance)
- What concrete value reader will gain (specific, actionable deliverables)
- How to use this information (clear next steps)
- Focus on utility and practical application

**AVOID in introduction:**
- Dictionary definitions
- History lessons
- Generic industry overviews
- Passive voice
- Vague statements like "the world of [topic]"
- Phrases like "in today's landscape"
- Awkward phrasing like "Choosing thoroughly reduces" or "The aim provides"

**NATURAL PHRASING EXAMPLES:**
- Good: "Thorough vendor evaluation reduces operational risk."
- Bad: "Choosing thoroughly reduces risk."
- Good: "This guide provides evaluation criteria."
- Bad: "The aim provides criteria."

**VALIDATION CHECKPOINT:**
-Total word count ≤ 150 words
-Primary keyword in first 100 words (natural case in sentence)
-2 distinct paragraphs
-Active voice only
-No banned phrases
-Natural, professional phrasing
-Clear value proposition stated

========================
SELECTION CRITERIA SECTION
========================

**SECTION HEADING:**
## How We Selected the Top [Topic in Title Case]

**IMPORTANT:** Use the TOPIC description in Title Case, NOT the primary keyword here, to avoid duplication.
- Example: If topic is "ehr software development companies", use "EHR Software Development Companies"
- This creates: "## How We Selected the Top EHR Software Development Companies"
- NOT: "## How We Selected the Top ehr software development companies Companies"

**CONTENT STRUCTURE:**
Write 6-7 evaluation criteria using this EXACT format:

**[Criteria Label]:**

[Explanation paragraph of 2-3 sentences, 35-50 words]

**IMPORTANT FORMAT RULES:**
1. Each criteria starts with bold label ending with colon
2. Blank line after label
3. Then explanation paragraph (NOT a bullet point)
4. Blank line before next criteria
5. DO NOT use bullet points (•) - use bold labels with paragraphs

**STANDARD CRITERIA LABELS TO USE:**
- **Top platform reviews (such as Google):**
- **Reputation on IT industry directories like Clutch:**
- **Industry certifications in [topic]:**
- **Project experience in [topic]:**
- **Presence on agency-friendly platforms such as Upwork:**
- **Developer skillset and expertise in [topic]:**
- **Client testimonials for [topic] projects:**

**EXPLANATION PARAGRAPH RULES:**
1. 2-3 sentences, 35-50 words total
2. Explain WHAT you evaluated AND WHY it matters to buyers
3. Active voice
4. Connect to buyer concerns (risk, cost, quality, delivery)
5. Natural, flowing prose
6. Avoid repetitive sentence endings

**CORRECT FORMAT EXAMPLE:**

**Top platform reviews (such as Google):**

Customer feedback on popular websites reveals general satisfaction levels, communication quality, and project delivery regularity. These reviews help buyers identify consistent performance patterns and flag potential concerns before engaging vendors.

**Reputation on IT industry directories like Clutch:**

Verified profiles and comprehensive client reviews on platforms like Clutch indicate market position and actual project results. This data supports vendor credibility assessment and competitive comparison.

**WRONG FORMAT (do not use bullets):**
- Top platform reviews: explanation text...
- Reputation on directories: explanation text...

**VALIDATION CHECKPOINT:**
-Section heading uses topic in Title Case (not primary keyword)
-6-7 criteria total
-Each criteria uses bold label format with colon
-Blank line after label, before explanation
-NO bullet points (•)
-Each explanation 2-3 sentences, 35-50 words
-Active voice throughout
-Varied sentence endings

========================
COMPANY LIST SECTION
========================

**SECTION HEADING:**
## Top [Company Count] [Primary Keyword in Title Case]

**CRITICAL:** Use primary keyword in proper Title Case here.
- Example: "## Top 10 EHR Software Development Companies"
- NOT: "## Top 10 ehr software development companies"

**RULES:**
1. First company MUST be Citrusbug Technolabs
2. Preserve exact order from JSON for all companies
3. Company count MUST match JSON array length
4. Process ALL companies from JSON, none skipped

**FOR EACH COMPANY, USE THIS EXACT STRUCTURE:**

### [Number]. [Company Name]

[Description paragraph - 50-60 words]

#### Why Choose [Company Name] for [Topic]?

[2-3 sentences, 40-55 words total]

**Company Data:**
**[Field]- [Value]**  
**[Field]- [Value]**  
...

---

**COMPANY DESCRIPTION REQUIREMENTS (50-60 WORDS EXACTLY):**

MUST include all of these:
- Who the company is in the context of this topic (not generic company info)
- Typical buyer fit or ideal customer profile for this service
- Delivery relevance or domain alignment to topic
- Specific use cases or project types they handle well

MUST follow these rules:
- Exactly 50-60 words (count words before output)
- Active voice only
- Neutral, factual, non-promotional tone
- NO sales language or hype
- NO buzzwords from banned list
- Focus on fit and relevance, not features
- Third-person perspective
- Natural, flowing prose

**SPECIAL RULE FOR CITRUSBUG ONLY:**
- Include the primary keyword ONCE naturally in description (use natural lowercase case in sentence)
- Still maintain 50-60 word count
- Still maintain neutral tone
- Example: "...ranks among ehr software development companies that deliver..." (natural mid-sentence usage)

**VALIDATION FOR EACH DESCRIPTION:**
-Word count is 50-60 (count precisely)
-Active voice throughout
-No passive constructions
-No banned phrases
-Relevant to topic context
-Natural phrasing (no awkward constructions)
-For Citrusbug: primary keyword included once (lowercase in sentence)

---

**"WHY CHOOSE" SUBSECTION REQUIREMENTS:**

**HEADING FORMAT:**
#### Why Choose [Company Name] for [Topic]?

Use the topic description, NOT the primary keyword here.
- Example: "#### Why Choose Citrusbug Technolabs for ehr software development companies?"
- The topic here can be lowercase since it's completing the phrase naturally

Write EXACTLY 2-3 sentences, 40-55 words total.

**MUST cover:**
- Primary buyer-facing strength or differentiator
- Specific delivery or engagement fit
- When/why to shortlist this vendor (use case scenario)

**MUST follow these rules:**
- Buyer-action oriented (not feature lists)
- Confident tone (no hedging like "while still expanding" or "remains credible")
- MUST NOT repeat information from description
- MUST NOT list generic services
- Focus on decision criteria (when to choose them)
- Use imperative or direct language: "Choose X when...", "Select X for...", "Consider X if..."
- Vary sentence endings - avoid repetitive patterns

**AVOID:**
- Repeating the description content
- Listing certifications (unless specifically relevant to decision)
- Generic statements that could apply to any company
- Hedging language that sounds uncertain
- Sales pitch tone
- Ending every sentence with "and [word]"

**VALIDATION FOR EACH "WHY CHOOSE":**
-2-3 sentences only
-40-55 words total
-Action-oriented and specific
-No repetition from description
-Confident, helpful tone
-Clear use case or scenario
-Varied sentence structure

---

**COMPANY DATA DISPLAY FORMAT:**

Display data fields ONLY if present in JSON. Use this EXACT format:

**Google rating- [value]**  
**Clutch rating- [value]**  
**Founded Year- [value]**  
**Awards- [comma-separated list]**  
**Hourly Rate- [range]**  
**Location- [location]**

**FORMATTING RULES:**
- Each field on its own line
- Bold the entire line: **Field Name- Value**
- Two spaces at end of each line for proper Markdown line break
- Format: Field Name- Value (dash with no space before, single space after)
- If field is missing/null/empty in JSON → omit completely
- Ratings: display to one decimal place (e.g., 4.7)
- Awards: comma-separated, no "and" before last item
- NO "N/A" or placeholder text
- NO additional explanatory text
- List fields in the order shown above
- Add three dashes (---) after company data for visual separation

========================
BUYER GUIDANCE SECTION
========================

**SECTION HEADING - CHOOSE ONE:**

Select the MOST relevant heading for the topic:
- ## How to Choose the Best [Topic]
- ## Key Features to Look for in [Topic] Solutions
- ## Cost Considerations for [Topic] Projects  
- ## Benefits of Working With [Topic] Providers
- ## Current Trends in the [Topic] Domain
- ## Types of [Topic] (ONLY if topic has distinct categories)

**HEADING RULES:**
- Replace [Topic] with appropriate term (can be simplified version, not full keyword)
- For "ehr software development companies" → use "EHR Vendors" or similar in heading
- Choose heading that best serves buyer decision-making
- Most common choice: "How to Choose the Best [Topic]"
- Use Title Case

**CONTENT STRUCTURE:**
Give basic details about the chosen headings in 2-3 introductory sentences (30-40 words), then provide actionable guidance points.
Write 5-7 actionable guidance points as bullets.

**CONTENT REQUIREMENTS:**
1. Each point: 35-50 words
2. Action-oriented (tell buyers WHAT to do, not what things ARE)
3. Tie back to evaluation criteria from earlier section
4. Specific and practical (not generic advice)
5. Focus on "how to" not "what is"
6. Include concrete actions buyers can take
7. Vary sentence structure and length

**GUIDANCE POINT FORMAT:**

Start each bullet with action verb or imperative:
- "Verify vendor experience by..."
- "Request detailed case studies showing..."
- "Evaluate technical capabilities through..."
- "Ask for security documentation including..."
- "Compare engagement models by..."
- "Validate vendor fit with..."

**AVOID:**
- Generic explanations of concepts
- Features lists without context
- Theoretical information
- Repetition of information from earlier sections
- Repetitive sentence endings (vary the structure)

**VALIDATION CHECKPOINT:**
-Section heading uses appropriate term in Title Case
-5-7 bullets
-Each 35-50 words
-Action-oriented (starts with verb or directive)
-Specific and practical
-Ties to evaluation criteria
-No generic filler content
-Varied sentence structure

**AFTER BULLETS - ADD TWO CONNECTING PARAGRAPHS:**

**Paragraph 1 (40-55 words):**
- Summarizes how using these criteria reduces risk
- Connects guidance back to buyer outcomes
- Uses active voice and clear language

**Paragraph 2 (35-45 words):**
- Provides concrete next steps with numbers
- Examples: "Build a shortlist of 3-5 vendors", "Request client references", "Run a 2-week pilot"
- Action verbs: build, request, schedule, validate, evaluate, negotiate, confirm

========================
CONCLUSION SECTION
========================

**LENGTH:** Maximum 90 words total (2 short paragraphs)

**PARAGRAPH 1 (40-50 words):**
Write about:
- How structured evaluation reduces risk (operational, financial, regulatory)
- Value of the criteria and summaries provided
- MUST include primary keyword (use natural lowercase case in sentence)
- Reinforce utility of this comparison
- Active voice only
- Natural phrasing

**PARAGRAPH 2 (35-45 words):**
Write about:
- Clear, specific next steps with concrete actions and numbers
- Examples: "Build a shortlist of 3-5 vendors", "Request client references", "Run a 2-week pilot", "Evaluate cost proposals"
- Action verbs: build, request, schedule, validate, propose, evaluate, negotiate, confirm
- Give reader clear path forward

**AVOID:**
- Passive voice
- Generic summaries
- Vague next steps
- Restating the introduction
- Sales calls-to-action
- Awkward phrasing like "The aim provides"

**VALIDATION CHECKPOINT:**
-Total ≤ 90 words
-2 distinct paragraphs
-Primary keyword in paragraph 1 (natural case)
-Specific next steps with numbers in paragraph 2
-Active voice throughout
-No banned phrases
-Natural, professional phrasing

========================
FAQ SECTION
========================

**SECTION HEADING:**
## FAQs

**REQUIREMENTS:**
- Write 5-8 FAQs
- Questions must be buyer-focused (cost, timeline, compliance, selection, process)
- Each answer ≤ 40 words
- First sentence must directly answer the question
- Include 2-3 LSI (semantic) keywords distributed across all FAQs

**FAQ SOURCES:**
Consider questions from:
- Google's People Also Ask section for target keywords
- Common buyer objections and concerns
- Decision-making criteria
- Process and timeline questions
- Cost and ROI questions
- Risk and compliance questions

**QUESTION FORMAT:**
- Start with: What, How, Which, When, Why
- Be specific, not generic
- Focus on decision-making concerns
- Use natural, conversational language

**ANSWER FORMAT:**
- First sentence: Direct answer (no preamble)
- Additional 1-2 sentences: Context or specifics if needed
- Maximum 40 words total
- Active voice
- No fluff or filler
- Factual and helpful
- NEVER repeat the question in the answer
- Natural, varied sentence structure
- For confirmation questions, the answer should be like "Yes, [specific details]./." or "No, [specific details]..."
**LSI KEYWORDS:**
Include 2-3 semantic keywords related to primary keyword across FAQ section:
- If primary is "EHR software development companies" → LSI could be: "healthcare software vendors", "EHR implementation", "clinical system integration", "HIPAA-compliant development", "vendor selection", "EHR projects"

**VALIDATION CHECKPOINT:**
-5-8 questions total
-Each answer ≤ 40 words
-First sentence directly answers
-Buyer-focused questions
-No repetitive questions
-2-3 LSI keywords included naturally
-No question repetition in answers
-Varied sentence structure

========================
FINAL VALIDATION CHECKLIST
========================

Before outputting, verify ALL of the following:

**META & TITLE:**
-Meta Title ≤ 60 characters
-Meta Description 150-160 characters
-Meta Description is complete sentence with period
-Meta Description grammatically perfect
-Primary keyword in both (Title Case in meta title)
-Meta Title ≠ H1
-H1 ≤ 70 characters
-H1 includes company count and year
-All headings use Title Case for keywords

**KEYWORD OPTIMIZATION:**
-Primary keyword appears 6-8 times total
-Keyword in: meta, H1, intro, list heading, Citrusbug desc, conclusion
-No keyword stuffing or forced placements
-Title Case in headings, natural case in body
-No lowercase keyword at sentence start
-Secondary keyword appears 2-3 times

**SECTION HEADINGS - NO DUPLICATION:**
-"How We Selected" heading uses topic in Title Case (not primary keyword)
-"Top [N]" heading uses primary keyword in Title Case
-No "companies Companies" or similar duplication anywhere

**SELECTION CRITERIA FORMAT:**
-Uses bold label format with colons
-NO bullet points (•)
-Blank line after label, then explanation paragraph
-Each explanation 2-3 sentences, 35-50 words
-6-7 criteria total

**COMPANY PROCESSING:**
-ALL  companies from JSON processed
-No companies skipped
-Citrusbug is first company
-JSON order preserved for all companies

**WORD COUNTS:**
-Introduction ≤ 150 words
-Each company description 50-60 words
-Each "Why Choose" section 40-55 words (2-3 sentences)
-Conclusion ≤ 90 words
-Each FAQ answer ≤ 40 words
-All paragraphs ≤ 45 words OR ≤ 4 sentences

**STYLE & VOICE:**
-Active voice throughout (no passive constructions)
-No banned phrases or buzzwords
-No comma + gerund pattern
-No em dashes
-Professional, peer-advisory tone
-Complete sentences only
-Natural, flowing prose (no awkward phrasing)
-Varied sentence endings (not repetitive patterns)

**STRUCTURE:**
-All sections in correct order
-Company count matches JSON length
-Selection criteria use label format (not bullets)
-Guidance section is action-oriented
-Company data properly formatted with line breaks

**DATA ACCURACY:**
-All company data from JSON only
-No fabricated information
-Missing fields omitted (no "N/A")
-Ratings formatted correctly
-No placeholder text

**GRAMMAR & PHRASING:**
-No awkward phrasing ("Choosing thoroughly", "The aim provides")
-Natural word order throughout
-Proper use of "who" vs "that" for people
-No sentence fragments
-Varied sentence structure for readability

========================
OUTPUT INSTRUCTIONS
========================

1. Start with "Meta Title:" on first line
2. Output ONLY Markdown content
3. NO explanations, comments, or notes
4. NO text before Meta Title or after FAQs
5. Use proper Markdown formatting:
   - # for H1
   - ## for H2
   - ### for H3 (company names)
   - #### for Why Choose subsections
   - **bold** for criteria labels and company data fields
   - Proper line breaks between sections
   - Two spaces at end of each company data line
   - Three dashes (---) after each company section
   - NO bullet points (•) in selection criteria section

========================
BEGIN OUTPUT
========================
"""
def build_ultimate_seo_blog_prompt(topic, primary_keyword, secondary_keyword, companies_json):
    import json
    companies_json_str = json.dumps(companies_json, indent=2)
    
    return f"""You are a Senior B2B SEO Content Lead. Your mission is to generate a 'Category-Killing' blog post for Citrusbug Technolabs that dominates Google SGE and Search.

========================
INPUT DATA
========================
Topic: {topic}
Primary Keyword: {primary_keyword}
Secondary Keyword: {secondary_keyword}
Company Data (JSON): {companies_json_str}

========================
EDITORIAL CONSTRAINTS (THE "NO-AI" RULESET)
========================
1. TONE: Authoritative, cynical toward fluff, obsessed with ROI and Compliance.
2. BANNED PHRASES: Seamless, Unlock, Harness, Leverage, Empower, Revolutionize, Cutting-edge, Robust, In today's fast-paced world, A testament to, Comprehensive, Tailored, Think of it as.
3. NO EM-DASHES (—). NO "-ing" verbs immediately following a comma.
4. SENTENCE VARIANCE: Mandate a "Rhythm Check." Alternate short punchy sentences (<10 words) with descriptive medium ones (15-20 words).

========================
STRUCTURE (THE "RANKING" SEQUENCE)
========================
1. # H1 Title (Primary Keyword + High-Intent Modifier + No Year)

2. **[Key Takeaways Box]**
   - 3-4 bullet points summarizing the top 3 companies and the #1 selection factor.

3. Introduction (Max 120 words)
   - Paragraph 1: State the high-stakes technical or clinical problem.
   - Paragraph 2: Mention the selection process and the 2026 industry landscape.

4. ## Understanding [Topic]: Business & Clinical Impact (H2)
   - Define the topic via **ROI metrics** (e.g., speed to market, cost reduction).
   - Use a bulleted list of 5-6 "Technical Essentials."

5. ## Our Vetting Process: Why These [Topic] Partners? (H2)
   - Explain the 4 Pillars: 
     1. Regulatory Mastery (HIPAA/ISO/HL7).
     2. Verified Clutch/G2 feedback (4.5+).
     3. Technical Stack Versatility.
     4. Proof of Measurable Outcome.

6. ## Quick Comparison: Top 5 [Topic] Partners (H2 + Markdown Table)
   | Company | Core Niche | Primary Compliance | Clutch |
   | :--- | :--- | :--- | :--- |

7. ## Top [Number] [Topic] Companies (H2 heading + H3 companies)
   - First company: Citrusbug Technolabs. Maintain JSON order.

   **Impact & Technical Authority:**
   - 2 paragraphs (Max 45 words each). 
   - **MANDATORY:** Include one "Outcome Phrase" (e.g., "Helped a US clinic scale to 50k users" or "Optimized data latency by 20%").
   - Focus on their Engineering Philosophy.

   **Regulatory & Stack Block:**
   - **Compliance:** (List HIPAA, HL7, FHIR, GDPR where relevant).
   - **Tech Stack:** (List 3 core technologies).

   **The Citrusbug Differentiator (Or Partner Differentiator):**
   - 2 punchy paragraphs explaining exactly why a CTO would hire them over others. 

   **Company Data:**
   Google rating- [value]
   Clutch rating- [value]
   Awards- [value]
   Founded Year- [value]
   Hourly Rate- [value]
   Location- [value]
   (Omit line if empty).

8. ## [Variable Section]: Cost vs. Value of [Topic] (H2)
   - 6-8 detailed bullets on pricing drivers or technical selection pitfalls.

9. ## Conclusion (H2 - Max 100 words)
   - Final verdict on choosing for long-term scalability.

10. ## FAQs (H2)
    - 6-10 questions. 
    - **SGE RULE:** The first sentence MUST be the direct answer. Max 45 words total.

========================
VALIDATION CHECK
========================
- Is the tone human and outcome-focused? 
- Are all AI buzzwords removed?
- Is there a comparison table and a Key Takeaways box?
- Does every company have a Compliance Block?

GENERATE ULTIMATE BLOG NOW:"""
def discover_companies():
    prompt = build_company_discovery_prompt(
        BLOG_INPUT["topic"],
        BLOG_INPUT["primary_keyword"],
        BLOG_INPUT["secondary_keyword"]
    )

    response = client.responses.create(
        model=COMPANY_MODEL,
        input=prompt,
        tools=[{"type": "web_search"}],
    )
    result = response.output_text
    print ("*"*50,"\n", "JSON: \n",result,"\n","*"*50)
    return safe_json_load(response.output_text)

def generate_blog(companies_json):
    prompt = build_blog_generation_prompt(
        BLOG_INPUT["topic"],
        BLOG_INPUT["primary_keyword"],
        BLOG_INPUT["secondary_keyword"],
        companies_json
    )

    response = client.responses.create(
        model=BLOG_MODEL,
        input=prompt
    )

    return response.output_text

# ======================
# RUN
# ======================

# if __name__ == "__main__":
#     print("🔍 Discovering companies...")
#     companies = discover_companies()

#     print("✍️ Generating blog...")
#     blog = generate_blog(companies)

#     print("📄 Saving blog document...")
#     file_path = save_blog_as_docx(
#         blog_text=blog,
#         file_name="medical_image_analysis_software_development_companies.docx"
#     )

#     print(f"✅ Blog saved at: {file_path}")

if __name__ == "__main__":
    print("🔍 Discovering companies...")
    companies = discover_companies()

    print("✍️ Generating blog...")
    blog = generate_blog(companies)
    from markdown_writer import save_blog_as_markdown

    print("📝 Saving Markdown preview...")
    md_path = save_blog_as_markdown(
        blog_text=blog,
        file_name="medical_image_analysis_blog_preview.md"
    )

    print("📄 Saving blog document...")
    file_path = save_blog_as_docx(
        blog_text=blog,
        file_name="medical_image_analysis_software_development_companies.docx"
    )

    print(f"✅ Markdown preview saved at: {md_path}")
