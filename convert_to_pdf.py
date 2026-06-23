#!/usr/bin/env python3
"""
Convert markdown documents to PDF using markdown to HTML conversion
and WeasyPrint for PDF generation.
"""

import os
import sys
import subprocess
from pathlib import Path
import markdown
from weasyprint import HTML

def markdown_to_html(md_file):
    """Convert markdown file to HTML"""
    with open(md_file, 'r') as f:
        md_content = f.read()
    
    html_content = markdown.markdown(md_content, extensions=['tables', 'fenced_code'])
    
    # Wrap in HTML template with styling
    html_template = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Healthcare AI Assistant - Documentation</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Roboto", "Oxygen", "Ubuntu", "Cantarell", "Fira Sans", "Droid Sans", "Helvetica Neue", sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 900px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        h1, h2, h3 {{
            color: #2c3e50;
            border-bottom: 2px solid #3498db;
            padding-bottom: 10px;
            margin-top: 30px;
        }}
        h1 {{
            font-size: 2.5em;
            border-bottom: 3px solid #3498db;
        }}
        h2 {{
            font-size: 1.8em;
            border-bottom: 2px solid #3498db;
        }}
        h3 {{
            font-size: 1.3em;
            border-bottom: 1px solid #ecf0f1;
        }}
        code {{
            background-color: #f4f4f4;
            padding: 2px 4px;
            border-radius: 3px;
            font-family: 'Courier New', monospace;
            font-size: 0.9em;
        }}
        pre {{
            background-color: #2c3e50;
            color: #ecf0f1;
            padding: 15px;
            border-radius: 5px;
            overflow-x: auto;
            font-size: 0.9em;
            line-height: 1.4;
        }}
        pre code {{
            background-color: transparent;
            color: inherit;
            padding: 0;
        }}
        table {{
            border-collapse: collapse;
            width: 100%;
            margin: 20px 0;
        }}
        table th, table td {{
            border: 1px solid #ddd;
            padding: 12px;
            text-align: left;
        }}
        table th {{
            background-color: #3498db;
            color: white;
            font-weight: bold;
        }}
        table tr:nth-child(even) {{
            background-color: #f9f9f9;
        }}
        ul, ol {{
            margin: 15px 0;
            padding-left: 30px;
        }}
        li {{
            margin: 8px 0;
        }}
        blockquote {{
            border-left: 4px solid #3498db;
            padding-left: 15px;
            margin-left: 0;
            color: #666;
            font-style: italic;
        }}
        a {{
            color: #3498db;
            text-decoration: none;
        }}
        a:hover {{
            text-decoration: underline;
        }}
        .emoji {{
            font-size: 1.2em;
            margin-right: 5px;
        }}
        hr {{
            border: none;
            border-top: 2px solid #ecf0f1;
            margin: 30px 0;
        }}
        @media print {{
            body {{
                max-width: 100%;
                background-color: white;
            }}
            h1, h2, h3 {{
                page-break-after: avoid;
            }}
            pre {{
                page-break-inside: avoid;
            }}
            table {{
                page-break-inside: avoid;
            }}
        }}
    </style>
</head>
<body>
    {html_content}
</body>
</html>"""
    
    return html_template

def html_to_pdf_via_chrome(html_file, pdf_file):
    """Convert HTML to PDF using WeasyPrint"""
    try:
        HTML(filename=html_file).write_pdf(pdf_file)
        print(f"✅ Generated PDF: {pdf_file}")
        return True
    except Exception as e:
        print(f"⚠️  WeasyPrint conversion failed: {e}")
        return False

def convert_markdown_to_pdf(md_file, pdf_file):
    """Main function to convert markdown to PDF"""
    print(f"\n📄 Processing: {md_file}")
    
    # Convert markdown to HTML
    html_content = markdown_to_html(md_file)
    
    # Save HTML file temporarily
    html_file = md_file.replace('.md', '.html')
    with open(html_file, 'w') as f:
        f.write(html_content)
    print(f"✓ Generated HTML: {html_file}")
    
    # Try to convert HTML to PDF
    if html_to_pdf_via_chrome(html_file, pdf_file):
        # Clean up HTML file
        os.remove(html_file)
        return True
    
    # Fallback: Try pandoc with HTML output if available
    try:
        result = subprocess.run(
            ['pandoc', html_file, '-o', pdf_file],
            capture_output=True,
            timeout=30
        )
        if result.returncode == 0:
            print(f"✅ Generated PDF: {pdf_file}")
            os.remove(html_file)
            return True
    except Exception as e:
        print(f"⚠️  Pandoc conversion failed: {e}")
    
    print(f"❌ Could not generate PDF for {md_file}")
    print(f"   Please use an online converter: https://markdown-to-pdf.com")
    print(f"   Or install Chrome/Chromium for automatic conversion")
    
    return False

def main():
    os.chdir('/Users/sudhersonjeyakodi/Projects/python/ai-patient-assist')
    
    files_to_convert = [
        ('DESIGN_DOCUMENT.md', 'DESIGN_DOCUMENT.pdf'),
        ('AGENT_TEACHING_GUIDE.md', 'AGENT_TEACHING_GUIDE.pdf'),
        ('README_DOCS.md', 'README_DOCS.pdf'),
    ]
    
    print("\n" + "="*60)
    print("🚀 Converting Markdown Documents to PDF")
    print("="*60)
    
    success_count = 0
    for md_file, pdf_file in files_to_convert:
        if os.path.exists(md_file):
            if convert_markdown_to_pdf(md_file, pdf_file):
                success_count += 1
        else:
            print(f"❌ File not found: {md_file}")
    
    print("\n" + "="*60)
    print(f"📊 Results: {success_count}/{len(files_to_convert)} PDFs generated")
    print("="*60 + "\n")
    
    # List generated PDFs
    print("📋 Available PDFs:")
    for _, pdf_file in files_to_convert:
        if os.path.exists(pdf_file):
            size = os.path.getsize(pdf_file) / 1024  # KB
            print(f"   ✅ {pdf_file} ({size:.1f} KB)")
        else:
            print(f"   ❌ {pdf_file} (not generated)")

if __name__ == '__main__':
    main()
