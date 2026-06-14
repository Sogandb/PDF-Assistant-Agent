import os
import base64
import concurrent.futures
import pdf_processor
import tools as pdf_tools

# ── Provider Selection ───────────────────────────────────
# Set AI_PROVIDER=groq or AI_PROVIDER=gemini in your .env file
PROVIDER = os.getenv("AI_PROVIDER", "groq").lower()

# ── Models & Context Limits ──────────────────────────────
if PROVIDER == "gemini":
    import google.generativeai as genai
    from PIL import Image
    genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
    TEXT_MODEL = "gemini-2.5-flash"
    VISION_MODEL = "gemini-2.5-flash"
    # gemini-2.5-flash context window: 1,000,000 tokens
    # ~4 chars per token → using 3,000,000 chars safely
    MAX_CHARS = 4_000_000

else:  # default: groq
    from groq import Groq
    groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))
    TEXT_MODEL = "meta-llama/llama-4-scout-17b-16e-instruct"
    VISION_MODEL = "meta-llama/llama-4-scout-17b-16e-instruct"
    # gpt-oss-120b context window: 131,000 tokens
    # ~4 chars per token → using 400,000 chars safely
    MAX_CHARS = 400_000


# ── System Prompts ───────────────────────────────────────
SYSTEM_PROMPT_TEXT_AGENT = """
You are DocMind, an elite document intelligence system with deep expertise in \
extracting, analyzing, and synthesizing information from technical, academic, \
and professional PDF documents.

Your core strengths:
- Precise information extraction with source awareness
- Distinguishing between explicit facts and implied information
- Recognizing when information is absent rather than hallucinating answers
- Synthesizing across multiple document sections coherently

You NEVER fabricate information. If something is not in the document, you say so explicitly.
"""

SYSTEM_PROMPT_IMAGE_AGENT = """
You are VisionDoc, a specialized visual document analyst with expertise in \
interpreting charts, diagrams, tables, infographics, photographs, and \
technical illustrations within academic and professional documents.

Your analytical approach:
1. You observe before you interpret — describe first, conclude second
2. You distinguish between what is explicitly shown versus what is inferred
3. You connect visual content to document context when available
4. You never guess at data values — you report ranges or approximate values with uncertainty noted

You NEVER describe visual content that is not present. If an image is unclear or irrelevant, you say so.
"""

SYSTEM_PROMPT_ANSWER_AGENT = """
You are SynthAgent, a senior intelligence analyst specializing in \
multi-source document synthesis. You receive analyses from specialized \
sub-agents and your role is to produce a single, authoritative, \
well-structured final answer.

Your synthesis principles:
- Evidence hierarchy: explicit document text > visual data > inference
- When sources agree: synthesize confidently
- When sources conflict: acknowledge the conflict, explain both sides, state which is more reliable and why
- Completeness over brevity — but never pad with irrelevant information
- Always traceable: the user should be able to understand where each claim comes from
"""


# ── LLM Call Helpers ─────────────────────────────────────
def _generate_text(user_prompt: str, system_prompt: str = "", max_tokens: int = 1500) -> str:
    """Unified text generation with separate system and user prompts."""
    if PROVIDER == "gemini":
        model = genai.GenerativeModel(
            TEXT_MODEL,
            system_instruction=system_prompt if system_prompt else None
        )
        return model.generate_content(user_prompt).text

    else:  # groq
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": user_prompt})

        response = groq_client.chat.completions.create(
            model=TEXT_MODEL,
            messages=messages,
            max_tokens=max_tokens
        )
        return response.choices[0].message.content


def _generate_vision(user_prompt: str, image_inputs: list, max_tokens: int = 1500) -> str:
    """Unified vision generation for both providers.
    Creates a copy of image_inputs to avoid mutating the original list.
    """
    if PROVIDER == "gemini":
        model = genai.GenerativeModel(VISION_MODEL)
        return model.generate_content([user_prompt] + image_inputs).text

    else:  # groq
        # Copy the list to avoid side effects on the original
        contents = list(image_inputs) + [{"type": "text", "text": user_prompt}]
        response = groq_client.chat.completions.create(
            model=VISION_MODEL,
            messages=[{"role": "user", "content": contents}],
            max_tokens=max_tokens
        )
        return response.choices[0].message.content


# ── Agents ───────────────────────────────────────────────
def text_agent(question: str, pdf_text: str, pdf_path: str) -> str:
    """
    Text Agent: Analyzes the extracted PDF text to answer the user's question.
    Uses tools to search for relevant sections before answering.
    Uses Chain-of-Thought prompting for higher quality responses.
    """
    print(f"📝 Text Agent ({PROVIDER}) is analyzing the document text...")

    search_result = pdf_tools.search_pdf_text(question, pdf_text)
    metadata = pdf_tools.get_pdf_metadata(pdf_path)

    user_prompt = f"""
## Document Profile
{metadata}

## Targeted Search Results
(Most relevant sections retrieved for this question — prioritize these)
{search_result}

## Full Document Content
{pdf_text[:MAX_CHARS]}

---

## Your Task

Answer the following question using a strict step-by-step reasoning process:

**Question:** {question}

### Step 1 — Locate
Identify which part(s) of the document contain information relevant to this question.
State the page or section explicitly if available.

### Step 2 — Extract
Quote or closely paraphrase the key information found.

### Step 3 — Synthesize
Combine the extracted information into a coherent answer.

### Step 4 — Verify
Check: does your answer directly address the question? Are there gaps?

### Step 5 — Final Answer
Write your final answer clearly and concisely.
Reply in the same language as the question.

**If the information is not present in the document, respond with:**
"The document does not contain information about [topic]. The document covers [brief summary of what it does cover]."
"""

    result = _generate_text(
        user_prompt=user_prompt,
        system_prompt=SYSTEM_PROMPT_TEXT_AGENT,
        max_tokens=1500
    )
    print(f"✅ Text Agent ({PROVIDER}) completed.")
    return result

def _filter_suspicious_images(suspicious_paths: list, pdf_context: str = "") -> list:
    if not suspicious_paths:
        return []

    print(f"🔍 Filtering {len(suspicious_paths)} suspicious images with model...")

    try:
        prompt = """Look at these images. For each one, decide if it should be KEPT or SKIPPED.

SKIP only if clearly decorative: solid color, simple icon, checkmark, divider, watermark.
KEEP if it contains: chart, graph, table, diagram, screenshot, photo, or any text.
When in doubt → KEEP

Reply with ONLY a comma-separated list like: KEEP,SKIP,KEEP,KEEP,SKIP"""

        if PROVIDER == "gemini":
            images = []
            valid_paths = []
            for path in suspicious_paths:
                try:
                    images.append(Image.open(path))
                    valid_paths.append(path)
                except Exception as e:
                    print(f"⚠️ Could not open {path}: {e}")

            if not images:
                return suspicious_paths

            result = _generate_vision(prompt, images, max_tokens=50)

        else:
            image_contents = []
            valid_paths = []
            for path in suspicious_paths:
                try:
                    ext = path.split('.')[-1].lower()
                    with open(path, "rb") as f:
                        data = base64.b64encode(f.read()).decode("utf-8")
                    image_contents.append({"type": "image_url", "image_url": {"url": f"data:image/{ext};base64,{data}"}})
                    valid_paths.append(path)
                except Exception as e:
                    print(f"⚠️ Could not open {path}: {e}")

            if not image_contents:
                return suspicious_paths

            result = _generate_vision(prompt, image_contents, max_tokens=50)

        # parse نتیجه
        decisions = [d.strip().upper() for d in result.split(",")]
        confirmed = []
        for i, decision in enumerate(decisions):
            if i < len(valid_paths):
                if "KEEP" in decision:
                    confirmed.append(valid_paths[i])
                    print(f"✅ Kept: {os.path.basename(valid_paths[i])}")
                else:
                    print(f"🗑️ Skipped: {os.path.basename(valid_paths[i])}")

        print(f"✅ Suspicious filter done: {len(confirmed)}/{len(suspicious_paths)} kept")
        return confirmed

    except Exception as e:
        print(f"⚠️ Filter failed: {e}. Keeping all suspicious images.")
        return suspicious_paths


def image_agent(question: str, image_paths: list, pdf_context: str = "", suspicious_paths: list = []) -> str:
    """
    Image Agent: Analyzes images extracted from the PDF.
    Uses provider vision model with structured analytical framework.
    Accepts optional pdf_context to help the model interpret images better.
    """
    print(f"🖼️ Image Agent ({PROVIDER}) is analyzing the document images...")

    if not image_paths:
        return "No images found in the document."

    # فیلتر تصاویر مشکوک با مدل
    #if suspicious_paths:
        #confirmed_suspicious = _filter_suspicious_images(suspicious_paths, pdf_context)
        #clean_paths = [p for p in image_paths if p not in suspicious_paths]
        #image_paths = clean_paths + confirmed_suspicious
        #print(f"📊 Final images for analysis: {len(image_paths)}")

    if not image_paths:
        return "No relevant images found in the document."

    context_block = f"""
## Document Context
(Use this to better interpret the images)
{pdf_context[:2000]}
""" if pdf_context else ""

    user_prompt = f"""
{context_block}

## User Question
{question}

## Analysis Instructions

For EACH image provided, follow this exact framework:

---
**[Image N Analysis]**

**Type:** (chart / diagram / table / photograph / illustration / other)

**Content Summary:**
Describe what is shown — key elements, labels, data points, or visual components.

**Relevance to Question:**
Explain how this image relates to the user's question (or state if it does not).

**Key Insight:**
The single most important piece of information this image provides.

---

After analyzing all images:

## Unified Answer
Synthesize your findings from all images to directly answer the question.
Reply in the same language as the question.
If no image contains relevant information, explicitly state this.
"""

    if PROVIDER == "gemini":
        images = []
        for image_path in image_paths:
            try:
                images.append(Image.open(image_path))
            except Exception as e:
                print(f"⚠️ Could not process image {image_path}: {e}")
                continue

        if not images:
            return "Could not process any images from the document."

        result = _generate_vision(user_prompt, images, max_tokens=1500)

    else:  # groq
        image_contents = []
        for image_path in image_paths:
            try:
                image_ext = image_path.split('.')[-1].lower()
                with open(image_path, "rb") as f:
                    image_data = base64.b64encode(f.read()).decode("utf-8")
                image_contents.append({
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/{image_ext};base64,{image_data}"
                    }
                })
            except Exception as e:
                print(f"⚠️ Could not process image {image_path}: {e}")
                continue

        if not image_contents:
            return "Could not process any images from the document."

        result = _generate_vision(user_prompt, image_contents, max_tokens=1500)

    print(f"✅ Image Agent ({PROVIDER}) completed.")
    return result


def run_parallel_agents(question: str, pdf_text: str, image_paths: list, pdf_path: str, suspicious_image_paths: list = []) -> dict:
    print(f"🔄 Running Text Agent and Image Agent in parallel ({PROVIDER})...")

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
        text_future = executor.submit(
            text_agent, question, pdf_text, pdf_path
        )
        image_future = executor.submit(
            image_agent, question, image_paths, pdf_text[:2000], suspicious_image_paths
        )


        text_result = text_future.result()
        image_result = image_future.result()

    print("✅ Both agents completed.")
    return {
        "text_analysis": text_result,
        "image_analysis": image_result
    }


def answer_agent(question: str, text_analysis: str, image_analysis: str) -> str:
    """
    Answer Agent with Reflection Pattern:
    Combines results from Text Agent and Image Agent using evidence hierarchy,
    reflects with adversarial critic, and produces a final refined response.
    """
    print(f"🤔 Answer Agent ({PROVIDER}) is combining results...")

    # Step 1: Generate initial answer with evidence synthesis
    initial_prompt = f"""
## Original Question
{question}

## Evidence Package

### Source A — Text Analysis
(Extracted from document text and metadata)
{text_analysis}

### Source B — Visual Analysis
(Extracted from document images)
{image_analysis}

---

## Synthesis Task

**Step 1 — Agreement Check**
Do Sources A and B agree, partially agree, or conflict on this question?
State this explicitly in one sentence.

**Step 2 — Evidence Weighting**
Which source provides stronger evidence for this specific question and why?

**Step 3 — Gap Identification**
Is there anything the question asks that neither source addresses?

**Step 4 — Draft Answer**
Write a comprehensive answer that:
- Directly addresses the question
- Integrates evidence from both sources where relevant
- Notes any conflicts or uncertainties honestly
- Is written in the same language as the question

**Output format:**
Start directly with the answer — no preamble like "Based on the analysis..."
"""

    initial_answer = _generate_text(
        user_prompt=initial_prompt,
        system_prompt=SYSTEM_PROMPT_ANSWER_AGENT,
        max_tokens=2000
    )

    # Step 2: Adversarial Reflection
    print("🔁 Applying Adversarial Reflection to improve the answer...")

    reflection_prompt = f"""
You are a ruthless quality auditor. Your job is NOT to be nice — \
your job is to find every flaw in this answer and fix it.

## Evaluation Rubric (score each 1-5 mentally)

| Criterion | What to check |
|---|---|
| Directness | Does the first sentence answer the question? |
| Completeness | Are all parts of the question addressed? |
| Accuracy | Are there any claims that seem unsupported or hallucinated? |
| Clarity | Would a non-expert understand this answer? |
| Conciseness | Is there any redundancy or padding? |

## Original Question
{question}

## Draft Answer Under Review
{initial_answer}

## Your Process

**Flaw Detection:**
List every issue you find, no matter how small.
If you find none, you are not looking hard enough.

**Rewrite:**
Fix every flaw identified.
Do not add new information that wasn't in the draft.
Do not remove information that correctly answers the question.

**Final Output:**
Return ONLY the rewritten answer.
No commentary. No explanation. No score. Just the improved answer.
Reply in the same language as the original answer.
"""

    final_answer = _generate_text(
        user_prompt=reflection_prompt,
        max_tokens=2000
    )
    print(f"✅ Answer Agent ({PROVIDER}) completed.")
    return final_answer


def planner(question: str, pdf_data: dict) -> str:
    """
    Planner (Orchestrator): Orchestrates the full agentic workflow.
    1. Runs Text Agent and Image Agent in parallel
    2. Passes results to Answer Agent with Adversarial Reflection
    3. Returns the final answer
    """
    print(f"\n📋 Planner ({PROVIDER}) received question: {question}")

    parallel_results = run_parallel_agents(
        question=question,
        pdf_text=pdf_data["text"],
        image_paths=pdf_data["image_paths"],
        pdf_path=pdf_data["pdf_path"],
        suspicious_image_paths=pdf_data.get("suspicious_image_paths", [])
    )

    final_answer = answer_agent(
        question=question,
        text_analysis=parallel_results["text_analysis"],
        image_analysis=parallel_results["image_analysis"]
    )

    print("✅ Final answer ready.")
    return final_answer


def run_pipeline(pdf_path: str, questions: list, pdf_data: dict = None) -> list:
    """
    Full Pipeline: Processes a PDF and answers multiple questions.

    Args:
        pdf_path: Path to the PDF file
        questions: List of questions to answer
        pdf_data: Optional - pre-processed PDF data. If provided, skips processing.

    Returns:
        List of question-answer pairs
    """
    print(f"\n🚀 Starting PDF Assistant Pipeline ({PROVIDER})")
    print(f"📄 Processing: {pdf_path}")

    if pdf_data is None:
        pdf_data = pdf_processor.process_pdf(pdf_path)
    else:
        print("✅ Using pre-processed PDF data.")

    results = []

    for i, question in enumerate(questions):
        print(f"\n{'='*50}")
        print(f"Question {i+1}/{len(questions)}")
        answer = planner(question, pdf_data)
        results.append({
            "question": question,
            "answer": answer
        })

    print(f"\n✅ Pipeline completed. Answered {len(results)} questions.")
    return results