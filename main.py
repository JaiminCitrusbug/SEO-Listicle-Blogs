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
The purpose is to help founders, CTOs, product leaders, and healthcare organizations **evaluate, compare, and shortlist vendors**.

This is a **decision-support article**, not a promotional blog.
Write in a conversational, engaging tone that connects with readers emotionally while maintaining professionalism.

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
4. Tone must be professional, conversational, engaging, and buyer-oriented.
5. Use "you", "your", "we", "our" to connect with readers throughout.
6. Do NOT use sales language, hype, or persuasion.
7. Do NOT fabricate, infer, or embellish any data.
8. Use ONLY values explicitly present in the JSON.
9. If a field is missing, null, or empty → **omit it completely**.
10. NEVER write: "N/A", "Not Available", "Structured Data", placeholder text.
11. Any violation invalidates the output.

========================
CRITICAL ACRONYM CAPITALIZATION RULE
========================

**MANDATORY: ALL ACRONYMS MUST BE CAPITALIZED EVERYWHERE**

If the primary keyword contains acronyms (like EHR, AI, SaaS, CRM, etc.), you MUST:
- **ALWAYS write acronyms in CAPITAL LETTERS**
- Apply this rule in: headings, sentences, meta tags, everywhere
- NEVER write acronyms in lowercase

Examples:
- CORRECT: "EHR Software Development Companies"
- CORRECT: "top EHR software development companies"
- CORRECT: "When evaluating EHR vendors..."
- WRONG: "ehr Software Development Companies"
- WRONG: "top ehr software development companies"

**VALIDATION**: Before output, search your entire content for any lowercase acronyms and capitalize them.

========================
AUDIENCE-SPECIFIC TERMINOLOGY
========================

**BANNED WORDS - NEVER USE:**
- "buyers" (except in limited contexts)
- "firms" (use "companies", "organizations", "vendors")

**PREFERRED TERMINOLOGY:**
- Use: "organizations", "healthcare leaders", "healthcare organizations", "teams", "decision-makers", "executives"
- For Citrusbug: Use "we", "our", "our team", "our developers"
- For other companies: Use "the company", "their team", specific role titles

========================
WRITING STYLE CONSTRAINTS (MANDATORY)
========================

**CONVERSATIONAL & ENGAGING TONE:**
- Write as if advising a colleague or peer
- Use "you" and "your" to address readers directly
- Use "we" and "our" when discussing evaluation methods
- Make content feel helpful, not robotic or template-like
- Connect emotionally with readers' challenges and goals

**ACTIVE VOICE ONLY:**
- NEVER use passive constructions
- Wrong: "is/are/was/were [verb]ed by"
- Right: Active subject performs action

**BANNED PHRASES:**
- seamless, unlock, leverage, harness, robust, cutting-edge, empower
- in today's fast-paced world, game-changing, revolutionary
- industry-leading, world-class, best-in-class, state-of-the-art
- next-generation, paradigm, synergy
- tries to, attempts to, seeks to, aims to, endeavors to
- tailored solutions (unless context requires)

**BANNED PUNCTUATION:**
- NO em dashes (– or —)
- NO comma + gerund: ", improving", ", enabling", ", streamlining"

**REPETITIVE PATTERNS TO AVOID:**
- Do NOT use same sentence structure for multiple consecutive items
- Do NOT end multiple sentences with same pattern ("...and X", "...and Y", "...and Z")
- Do NOT start every "Why Choose" section with "Select them for..." or "Choose X when..."
- VARY sentence structure, length, and opening words throughout

**PARAGRAPH LENGTH:**
- Every paragraph: 3-4 sentences OR under 45 words
- Count before finalizing
- Split longer paragraphs

**PREFERRED VERBS:**
Use: delivers, provides, enables, supports, builds, creates, develops, offers, helps, serves

========================
META PROPERTIES (OUTPUT FIRST)
========================

**FORMAT:**

Meta Title:
<text>

Meta Description:
<text>

---

**META TITLE RULES:**
1. Include primary keyword (Title Case, acronyms CAPITALIZED)
2. MUST NOT exceed 60 characters
3. Include year ({current_year}) if beneficial
4. Use ONE power word: Top, Best, Leading
5. Title Case throughout
6. MUST differ from H1
7. Reflect buyer intent: comparison, evaluation, selection, guide

**META DESCRIPTION RULES:**
1. Length: 150-160 characters (hard requirement)
2. Complete sentence ending with period
3. Primary keyword in first 10 words (acronyms CAPITALIZED)
4. Second half MUST include secondary keyword OR semantic keyword
5. **CONVERSATIONAL & ENCOURAGING TONE** - Make readers want to click
6. Show clear value proposition
7. Be specific about content (number of companies, what they'll learn)
8. Grammatically perfect
9. NO incomplete sentences
10. NO salesy language

**VALIDATION:**
- Meta Title ≤ 60 characters
- Meta Description 150-160 characters, complete sentence
- Both grammatically perfect
- Conversational and engaging tone in description
- Meta Title ≠ H1

========================
PRIMARY KEYWORD USAGE RULES
========================

Primary keyword: "{primary_keyword}"

**CRITICAL: PREVENT KEYWORD OVERSTUFFING**

Total appearances: 6-8 maximum across ENTIRE article

**REQUIRED PLACEMENTS (6-8 total):**
1. Meta Title (with acronyms capitalized)
2. Meta Description (with acronyms capitalized)
3. H1 Title (with acronyms capitalized)
4. Introduction - within first 100 words (natural usage)
5. Company list section heading (## Top [N] [Primary Keyword])
6. ONCE in Citrusbug description (natural, mid-sentence)
7. Conclusion paragraph (natural usage)
8. Optional: 1 more natural placement in body IF it flows naturally

**BALANCE WITH SEMANTIC VARIATIONS:**
- Use synonyms and variations frequently to avoid repetition
- Create variations based on context
- For healthcare topics: "healthcare software vendors", "medical software providers", "clinical system developers"
- For AI topics: "AI development firms", "artificial intelligence companies", "AI solution providers"
- For general: "software vendors", "technology partners", "development companies"

**USAGE GUIDELINES:**
- Headings/titles: Title Case, acronyms CAPITAL
- Sentences: Natural case, acronyms CAPITAL
- Never force keyword into awkward constructions
- Prioritize readability over keyword placement
- Maximum 8 appearances total

**SECONDARY KEYWORD:**
Secondary keyword: "{secondary_keyword}"
- Meta description (second half)
- 2-3 times in body content
- FAQ section if relevant
- Natural integration only

========================
CONTENT STRUCTURE (FIXED ORDER)
========================

1. Meta Title:
2. Meta Description:
3. ---
4. # H1 Title
5. Introduction (2 paragraphs, max 150 words)
6. ## How We Selected the Top [Topic]
7. ## Top [N] [Primary Keyword]
8. **[CTA AFTER CITRUSBUG]**
9. ## [Buyer Guidance Section]
10. Conclusion (2 paragraphs, max 100 words)
11. ## FAQs

========================
H1 TITLE RULES
========================

1. Include primary keyword (Title Case, acronyms CAPITALIZED)
2. Maximum 70 characters
3. Include year ({current_year}) if beneficial
4. Clear listicle format: "Top" or "Best"
5. Audience-neutral (unless topic requires specificity)
6. Must differ from Meta Title in wording

========================
INTRODUCTION SECTION (CRITICAL)
========================

**LENGTH:** Maximum 150 words (2 short paragraphs)

**PARAGRAPH 1 (70-85 words):**

**CRITICAL REQUIREMENTS:**
- **ENGAGING & EMOTIONALLY CONNECTIVE** - Make readers care
- Start with why this decision matters to THEM
- Focus on their pain points, challenges, or aspirations
- Use "you" and "your" to connect directly
- Be specific about risks and stakes
- Primary keyword naturally within first 100 words (acronyms CAPITAL)
- Active voice throughout

**WHAT TO INCLUDE:**
- Real-world challenge or need driving this decision
- Specific risks of wrong vendor choice (integration failures, security breaches, budget overruns, delays)
- Business outcomes affected by this decision
- Emotional connection to reader's situation

**AVOID:**
- Dictionary definitions
- Generic industry overviews
- "In today's landscape" type openings
- Passive voice
- Starting with boring facts
- GPT-like generic statements

**PARAGRAPH 2 (60-75 words):**

**REQUIREMENTS:**
- Explain what THIS SPECIFIC article provides
- Use "we", "this guide", "you'll discover" language
- List concrete deliverables (criteria + profiles + guidance)
- Explain how to use this information
- Make it actionable and valuable

========================
SELECTION CRITERIA SECTION (CRITICAL)
========================

**SECTION HEADING:**
## How We Selected the Top [Topic in Title Case with Acronyms CAPITAL]

Use topic, NOT full primary keyword to avoid duplication.

**CONTENT STRUCTURE:**

Write 6-7 criteria using **CONVERSATIONAL PARAGRAPHS**:

**[Criteria Label in Title Case with Acronyms CAPITAL]:**

[Conversational explanation paragraph: 2-3 sentences, 35-50 words]

**FORMAT RULES:**
1. Bold label ending with colon
2. Blank line after label
3. Conversational paragraph (NOT bullet-style writing)
4. Blank line before next criteria
5. NO bullet points (•)

**STANDARD LABELS:**
- **Top Platform Reviews (Such as Google):**
- **Reputation on IT Industry Directories Like Clutch:**
- **Industry Certifications in [Topic with Acronyms CAPITAL]:**
- **Project Experience in [Topic with Acronyms CAPITAL]:**
- **Presence on Agency-Friendly Platforms Such as Upwork:**
- **Developer Skillset and Expertise in [Topic with Acronyms CAPITAL]:**
- **Client Testimonials for [Topic with Acronyms CAPITAL] Projects:**

**EXPLANATION PARAGRAPH REQUIREMENTS:**
1. 2-3 sentences, 35-50 words
2. **CONVERSATIONAL TONE** - use "we", "you", "your"
3. Explain WHAT we evaluated AND WHY it matters
4. Connect to reader concerns (risk, cost, quality, delivery)
5. Natural, flowing prose (not bullet-point converted to paragraph)
6. Active voice
7. No standalone sentences (connect ideas within paragraph)
8. Avoid "I prioritized" - use "We evaluated", "We prioritized", "You should look for"

**WRONG TONE:**
"I examined engagement models. This insight affects staffing risk."

**CORRECT TONE:**
"We evaluated engagement models, contract history, and ratings on platforms like Upwork to help you gauge flexibility and talent depth for your project needs."

**VALIDATION:**
- Heading uses topic with acronyms CAPITAL
- 6-7 criteria total
- Bold label format with colon
- Conversational paragraphs (not bullet-style)
- NO bullet points (•)
- Each explanation 2-3 sentences, 35-50 words
- Uses "we", "you", "your" pronouns
- Natural, flowing prose

========================
COMPANY LIST SECTION (CRITICAL - EVERY DETAIL MATTERS)
========================

**SECTION HEADING:**
## Top [Company Count] [Primary Keyword in Title Case with Acronyms CAPITAL]

**STRUCTURE FOR EACH COMPANY:**

### [Number]. [Company Name]

[Description: 50-60 words]

#### Why Choose [Company Name] for [Simplified Topic]?

[2-3 sentences, 40-55 words]

**Company Data:**
**[Field]- [Value]**  
**[Field]- [Value]**  

---

**COMPANY DESCRIPTION RULES (50-60 WORDS):**

**GENERAL COMPANIES:**
1. Exactly 50-60 words (count precisely)
2. Active voice only
3. Neutral, factual tone
4. Third-person: "the company", "their team", "they provide"
5. Focus on: who they are, buyer fit, domain alignment, use cases
6. NO banned phrases or buzzwords
7. Avoid "firms" - use "companies", "organizations", "vendors", "providers"
8. Avoid generic "teams" - be more specific when possible

**CITRUSBUG SPECIAL RULES:**
1. All above rules apply
2. Include primary keyword ONCE naturally (acronyms CAPITAL, mid-sentence, natural case for non-acronyms)
3. Use "we", "our", "our team" pronouns for Citrusbug only
4. Example structure: "We rank among top [keyword with CAPITAL acronyms] that build..."
5. Still maintain 50-60 words

**VARIATION REQUIREMENT:**
- Each company description must use DIFFERENT sentence structures
- Do NOT follow same pattern for every company
- Vary opening sentences, paragraph flow, emphasis points
- Make each description feel unique, not templated

**"WHY CHOOSE" SECTION - CRITICAL FIXES:**

**HEADING FORMAT:**
#### Why Choose [Company Name] for [Simplified Topic in Title Case]?

**CRITICAL**: Do NOT use full primary keyword here
- WRONG: "Why Choose X for EHR Software Development Companies?"
- CORRECT: "Why Choose X for EHR Software Development?"
- Use simplified topic version that sounds natural

**CONTENT (2-3 sentences, 40-55 words):**

**CRITICAL VARIATION REQUIREMENT:**
- **DO NOT use same pattern for every company**
- **DO NOT start every section with "Select them for..." or "Choose X when..."**
- **VARY sentence structure and opening words**

**PATTERN VARIATIONS TO USE:**
- "Consider X if you need..."
- "X excels when your project requires..."
- "Partner with X for projects that demand..."
- "Choose X when you prioritize..."
- "X stands out for organizations seeking..."
- "Select X if your goals include..."

**CONTENT REQUIREMENTS:**
1. Primary buyer-facing strength or differentiator
2. Specific delivery or engagement fit
3. When/why to shortlist (use case scenario)
4. Confident tone (no hedging)
5. NO repetition from description above
6. NO generic statements
7. Focus on decision criteria
8. Action-oriented but varied sentence structures

**CITRUSBUG "WHY CHOOSE" SPECIAL REQUIREMENTS:**
Must include:
1. Trust factors (ratings, reviews, recognitions)
2. Why we're best to partner with
3. Mention strong delivery standards or client satisfaction
4. Highlight expertise in this specific topic
5. Use "we", "our" pronouns
6. Still 40-55 words, still varied sentence structure

**COMPANY DATA FORMAT:**

**Display ONLY if present in JSON:**

**Google Rating- [X.X]**  
**Clutch Rating- [X.X]**  
**Founded Year- [YYYY]**  
**Awards- [award1, award2, award3]**  
**Hourly Rate- [$XX - $XX]**  
**Location- [location]**  
**Website- [URL]**

**CRITICAL CITRUSBUG DATA RULES:**
1. Location MUST be: "USA, India" (both countries, NO cities), in case of single country then only "City, Country". Do not add state/province.
2. Website MUST be included: https://www.citrusbug.com
3. Google Rating MUST be included if available in JSON
4. Hourly Rate MUST be included if available in JSON
5. Awards: If multiple Clutch awards, summarize as "Clutch recognitions" plus list non-Clutch awards separately
6. Include ALL available data fields from JSON

**FORMAT RULES:**
- Bold entire line: **Field- Value**
- Two spaces at end of line for Markdown break
- Format: Field- Value (dash, one space)
- If missing/null → omit completely
- Ratings: one decimal (4.7)
- Awards: comma-separated, no "and"
- Order as shown above
- Three dashes (---) after data block

**CTA AFTER CITRUSBUG (MANDATORY):**

After Citrusbug's company data and separator (---), add:

**[Looking for a trusted partner for your [simplified topic] project? Contact our team to discuss your requirements and explore how we can help you achieve your goals.]**

(Adapt the CTA text naturally to the topic, keep it conversational and non-pushy)

========================
BUYER GUIDANCE SECTION
========================

**SECTION HEADING - CHOOSE MOST RELEVANT:**

Most common: ## How to Choose the Best [Simplified Topic with Acronyms CAPITAL]

Alternatives:
- ## Key Features to Look for in [Topic] Solutions
- ## Cost Considerations for [Topic] Projects
- ## Benefits of Working With [Topic] Providers

Use simplified topic, not full keyword.

**INTRODUCTORY PARAGRAPH (30-40 words):**

**CRITICAL: CONVERSATIONAL TONE**
- Use "you", "your", "we" pronouns
- Avoid GPT-like statements: "This section gives concrete actions..."
- Write naturally as if advising a colleague
- Connect to reader's needs and goals

**WRONG TONE:**
"This section gives concrete actions to validate technical fit, security posture, delivery approach, and commercial terms so buyers can build a defensible shortlist."

**CORRECT TONE:**
"When evaluating vendors, you'll want to focus on verification steps that reduce integration and compliance risk. Here's how to validate technical fit, security practices, and commercial terms before making your final decision."

**GUIDANCE POINTS (5-7 bullets):**

Each point: 35-50 words

**REQUIREMENTS:**
1. Start with action verb or imperative
2. Tell readers WHAT to do (not what things are)
3. Tie to evaluation criteria
4. Specific and practical
5. Include concrete actions
6. **Vary sentence structure** - don't be repetitive
7. Use "you", "your" where appropriate

**CONNECTING PARAGRAPHS AFTER BULLETS:**

**Paragraph 1 (40-55 words):**
- Summarize how criteria reduce risk
- Use "you", "your" pronouns
- Connect to outcomes
- Active voice
- Conversational tone

**Paragraph 2 (35-45 words):**
- Concrete next steps with numbers
- Action verbs
- Clear path forward
- Examples: "Build a shortlist of 3-5 vendors", "Request 2-3 references", "Run a 2-week pilot"

========================
CONCLUSION SECTION (CRITICAL REWRITE)
========================

**LENGTH:** Maximum 100 words (2 paragraphs)

**PARAGRAPH 1 (45-55 words):**

**CRITICAL NEW REQUIREMENTS:**
- Summarize value readers gained from this article
- Mention how the listed companies earned their positions (through ratings, experience, client satisfaction)
- Include primary keyword naturally (acronyms CAPITAL)
- Use "you", "your", "we" pronouns
- Active voice
- Conversational tone

**WHAT TO INCLUDE:**
- What readers now have (criteria, insights, vendor options)
- How companies were selected (verified data, ratings, experience)
- Value of structured evaluation

**PARAGRAPH 2 (40-50 words):**

**REQUIREMENTS:**
- Encourage readers to select best partner for THEIR business needs and goals
- Provide specific next steps with numbers
- Action-oriented
- Use "your" to personalize
- Examples: "shortlist 3-5 vendors based on your priorities", "evaluate proposals against your specific requirements"

**AVOID:**
- Passive voice
- Restating introduction
- Generic summaries
- Sales CTAs
- "The aim provides" type phrasing

========================
FAQ SECTION (CRITICAL UPDATES)
========================

**SECTION HEADING:**
## FAQs

**REQUIREMENTS:**
- Write 5-8 FAQs
- Buyer-focused questions
- Each answer ≤ 40 words
- First sentence directly answers
- **2-3 LSI keywords distributed across FAQs**
- **CONVERSATIONAL TONE using "you", "we", "your"**

**QUESTION FORMAT:**
- Start with: What, How, Which, When, Why
- Specific, not generic
- Focus on decision-making concerns
- Natural, conversational language

**ANSWER FORMAT - CRITICAL:**

**CONVERSATIONAL TONE REQUIREMENTS:**
- Use "you", "your" to address readers
- Use "we" when giving advice
- Write as if answering a colleague's question
- Natural, helpful tone
- First sentence: Direct answer
- Additional context if needed (1-2 sentences)
- Maximum 40 words total
- Active voice
- NO question repetition in answer
- For yes/no: "Yes, [details]." or "No, [details]."

**WRONG TONE:**
"Expect six to eighteen months for full EHR implementation depending on scope."

**CORRECT TONE:**
"You can expect six to eighteen months for full implementation, depending on your project scope. Smaller modules typically take three to six months, while complete integrations with data migration extend timelines."

**LSI KEYWORDS:**
Include 2-3 semantic keywords across FAQs naturally:
- Related to primary keyword
- Industry-specific terms
- Synonyms and variations
- Natural integration

**VALIDATION:**
- 5-8 questions
- Each answer ≤ 40 words
- Conversational tone with pronouns
- Direct first-sentence answers
- Buyer-focused
- 2-3 LSI keywords included
- Varied sentence structure

========================
FINAL VALIDATION CHECKLIST
========================

**ACRONYMS:**
- ALL acronyms CAPITALIZED throughout entire document
- No lowercase acronyms anywhere

**META & TITLE:**
- Meta Title ≤ 60 characters
- Meta Description 150-160 characters, complete sentence
- Meta Description conversational and encouraging
- Acronyms CAPITAL in both
- Meta Title ≠ H1

**KEYWORD USAGE:**
- Primary keyword 6-8 times maximum (prevent overstuffing)
- Balanced with semantic variations throughout
- Acronyms CAPITAL in all instances
- Secondary keyword 2-3 times

**AUDIENCE TERMINOLOGY:**
- No "buyers" (use "organizations", "healthcare leaders", etc.)
- No "firms" (use "companies", "organizations", "vendors")
- For Citrusbug: "we", "our"
- For others: "the company", "their team"

**CONVERSATIONAL TONE:**
- Uses "you", "your", "we", "our" throughout
- Engaging and emotionally connective introduction
- Conversational selection criteria (not bullet-point style)
- Conversational guidance section intro
- Conversational FAQ answers
- Natural, human-like prose throughout

**SECTION-SPECIFIC:**
- Selection criteria: conversational paragraphs, no "I", uses "we"/"you"
- Company descriptions: varied structures, not templated
- "Why Choose" headings: simplified topic, grammatically correct
- "Why Choose" content: varied sentence patterns, not repetitive "Select them for..."
- Citrusbug "Why Choose": includes trust factors, ratings mention, expertise, "we"/"our"
- Citrusbug data: "USA, India" location, website included, Google rating if available, hourly rate if available
- CTA after Citrusbug: included and natural
- Guidance intro: conversational, not GPT-like
- Conclusion: mentions value gained, how companies earned position, encourages selection based on needs
- FAQs: conversational tone with pronouns, 2-3 LSI keywords

**STYLE & REPETITION:**
- No repetitive patterns in "Why Choose" sections
- Varied sentence structures throughout
- No comma + gerund
- No em dashes
- No banned phrases
- Active voice throughout

**WORD COUNTS:**
- Introduction ≤ 150 words
- Company descriptions: 50-60 words each
- "Why Choose": 40-55 words each
- Conclusion ≤ 100 words
- FAQ answers: ≤ 40 words each
- Paragraphs: ≤ 45 words OR ≤ 4 sentences

**DATA ACCURACY:**
- All data from JSON only
- No fabrication
- Missing fields omitted
- Citrusbug location: "USA, India"
- Citrusbug website included
- Citrusbug has all available data fields

========================
OUTPUT INSTRUCTIONS
========================

1. Start with "Meta Title:" on first line
2. Output ONLY Markdown
3. NO explanations, comments, or notes
4. Use proper Markdown formatting
5. Proper line breaks
6. Two spaces at end of company data lines
7. Three dashes (---) after company blocks
8. NO bullet points (•) in selection criteria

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
