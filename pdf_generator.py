#!/usr/bin/env python3
"""
Simple PDF generation from Markdown using WeasyPrint
"""

import os
from pathlib import Path
import markdown
from weasyprint import HTML, CSS
from io import StringIO

def markdown_to_pdf(md_file, pdf_file):
    """Convert markdown directly to PDF using WeasyPrint"""
    
    print(f"\n📄 Processing: {md_file}")
    
    # Read markdown file
    with open(md_file, 'r', encoding='utf-8') as f:
        md_content = f.read()
    
    # Convert markdown to HTML
    html_content = markdown.markdown(
        md_content,
        extensions=['tables', 'fenced_code', 'nl2br']
    )
    
    # Wrap in HTML template with styling
    html_template = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Documentation</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        @page {{
            size: A4;
            margin: 2cm;
            @bottom-center {{
                content: "Page " counter(page) " of " counter(pages);
                font-size: 10px;
                color: #999;
            }}
        }}
        
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            background-color: white;
        }}
        
        h1, h2, h3, h4, h5, h6 {{
            color: #2c3e50;
            margin-top: 1.5em;
            margin-bottom: 0.8em;
            page-break-after: avoid;
        }}
        
        h1 {{
            font-size: 2em;
            border-bottom: 3px solid #3498db;
            padding-bottom: 0.5em;
        }}
        
        h2 {{
            font-size: 1.5em;
            border-bottom: 2px solid #3498db;
            padding-bottom: 0.3em;
        }}
        
        h3 {{
            font-size: 1.2em;
        }}
        
        p {{
            margin-bottom: 1em;
        }}
        
        code {{
            background-color: #f4f4f4;
            padding: 2px 6px;
            border-radius: 3px;
            font-family: 'Courier New', monospace;
            font-size: 0.95em;
            color: #c7254e;
        }}
        
        pre {{
            background-color: #2c3e50;
            color: #ecf0f1;
            padding: 1em;
            border-radius: 5px;
            overflow-x: auto;
            font-size: 0.85em;
            line-height: 1.4;
            margin: 1em 0;
            page-break-inside: avoid;
        }}
        
        pre code {{
            background-color: transparent;
            color: inherit;
            padding: 0;
        }}
        
        table {{
            border-collapse: collapse;
            width: 100%;
            margin: 1em 0;
            page-break-inside: avoid;
        }}
        
        table th, table td {{
            border: 1px solid #ddd;
            padding: 10px;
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
            margin: 1em 0;
            padding-left: 2em;
        }}
        
        li {{
            margin: 0.5em 0;
        }}
        
        blockquote {{
            border-left: 4px solid #3498db;
            padding-left: 1em;
            margin: 1em 0;
            color: #666;
            font-style: italic;
            page-break-inside: avoid;
        }}
        
        a {{
            color: #3498db;
            text-decoration: none;
        }}
        
        a:visited {{
            color: #8e44ad;
        }}
        
        hr {{
            border: none;
            border-top: 2px solid #ecf0f1;
            margin: 2em 0;
            page-break-after: avoid;
        }}
        
        .emoji {{
            margin-right: 0.3em;
        }}
        
        strong, b {{
            font-weight: bold;
            color: #2c3e50;
        }}
        
        em, i {{
            font-style: italic;
        }}
    </style>
</head>
<body>
    {html_content}
</body>
</html>"""
    
    # Generate PDF
    try:
        HTML(string=html_template, base_url=os.getcwd()).write_pdf(pdf_file)
        size = os.path.getsize(pdf_file) / 1024
        print(f"✅ Generated: {pdf_file} ({size:.1f} KB)")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    os.chdir('/Users/sudhersonjeyakodi/Projects/python/ai-patient-assist')
    
    files = [
        ('DESIGN_DOCUMENT.md', 'DESIGN_DOCUMENT.pdf'),
        ('AGENT_TEACHING_GUIDE.md', 'AGENT_TEACHING_GUIDE.pdf'),
        ('README_DOCS.md', 'README_DOCS.pdf'),
    ]
    
    print("\n" + "="*70)
    print("🚀 Converting Markdown Documents to PDF with WeasyPrint")
    print("="*70)
    
    success = 0
    for md_file, pdf_file in files:
        if os.path.exists(md_file):
            if markdown_to_pdf(md_file, pdf_file):
                success += 1
        else:
            print(f"❌ Not found: {md_file}")
    
    print("\n" + "="*70)
    print(f"✨ Complete: {success}/{len(files)} PDFs generated")
    print("="*70)
    
    # List generated PDFs
    print("\n📋 Generated Files:")
    for _, pdf_file in files:
        if os.path.exists(pdf_file):
            size = os.path.getsize(pdf_file) / 1024
            print(f"   ✅ {pdf_file:40} ({size:6.1f} KB)")

if __name__ == '__main__':
    main()
