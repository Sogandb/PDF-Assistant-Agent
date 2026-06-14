from IPython.display import display, HTML
from datetime import datetime

def log_step(step_name: str, emoji: str = "🔹"):
    """Print a formatted step header to track workflow progress."""
    print(f"\n{emoji} {step_name}")
    print("-" * 50)

def display_answer(question: str, answer: str):
    """Display the final answer in a clean, readable HTML format."""
    html = f"""
    <div style="
        font-family: system-ui;
        border: 2px solid transparent;
        border-radius: 14px;
        padding: 16px;
        margin: 10px 0;
        background: linear-gradient(#fff, #fff) padding-box,
                    linear-gradient(135deg, #3b82f6, #9333ea) border-box;
        box-shadow: 0 4px 12px rgba(0,0,0,.08);
    ">
        <div style="font-weight:700; font-size:14px; color:#3b82f6; margin-bottom:8px;">
            ❓ Question
        </div>
        <div style="margin-bottom:12px; color:#111;">
            {question}
        </div>
        <div style="font-weight:700; font-size:14px; color:#9333ea; margin-bottom:8px;">
            ✅ Answer
        </div>
        <div style="color:#111; line-height:1.6;">
            {answer.replace(chr(10), '<br>')}
        </div>
        <div style="font-size:11px; color:#999; margin-top:12px;">
            Generated at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        </div>
    </div>
    """
    display(HTML(html))

def display_pdf_info(pdf_data: dict):
    """Display a summary of the processed PDF."""
    html = f"""
    <div style="
        font-family: system-ui;
        border: 2px solid transparent;
        border-radius: 14px;
        padding: 16px;
        margin: 10px 0;
        background: linear-gradient(#fff, #fff) padding-box,
                    linear-gradient(135deg, #22c55e, #3b82f6) border-box;
        box-shadow: 0 4px 12px rgba(0,0,0,.08);
    ">
        <div style="font-weight:700; font-size:14px; margin-bottom:12px;">
            📄 PDF Processed Successfully
        </div>
        <div style="color:#111;">
            <b>File:</b> {pdf_data['pdf_path']}<br>
            <b>Text Length:</b> {len(pdf_data['text'])} characters<br>
            <b>Images Found:</b> {len(pdf_data['image_paths'])} images
        </div>
    </div>
    """
    display(HTML(html))

def display_agent_result(agent_name: str, result: str, emoji: str = "🤖"):
    """Display individual agent results during the workflow."""
    html = f"""
    <div style="
        font-family: system-ui;
        border-left: 4px solid #3b82f6;
        border-radius: 8px;
        padding: 12px 16px;
        margin: 8px 0;
        background: #f8fafc;
    ">
        <div style="font-weight:700; font-size:13px; color:#3b82f6; margin-bottom:6px;">
            {emoji} {agent_name}
        </div>
        <div style="color:#111; font-size:13px; line-height:1.5;">
            {result[:500]}{'...' if len(result) > 500 else ''}
        </div>
    </div>
    """
    display(HTML(html))
