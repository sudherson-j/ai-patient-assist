#!/usr/bin/env python3
"""
Generate PDFs from markdown using fpdf2 - pure Python library
"""

import os
import re
from pathlib import Path
import markdown
from fpdf import FPDF

class MarkdownToPDF:
    """Convert markdown to PDF using FPDF"""
    
    def __init__(self):
        self.pdf = FPDF(orientation='P', unit='mm', format='A4')
        self.pdf.set_auto_page_break(auto=True, margin=15)
        self.pdf.add_page()
        # Use built-in fonts instead of system fonts
        self.current_y = self.pdf.y
    
    def markdown_to_pdf(self, md_file, pdf_file):
        """Convert markdown file to PDF"""
        
        print(f"\n📄 Processing: {md_file}")
        
        # Read markdown file
        with open(md_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Convert markdown to HTML then extract text
        html_content = markdown.markdown(content)
        
        # Parse HTML and extract text with formatting
        self.process_html_content(html_content)
        
        # Save PDF
        try:
            self.pdf.output(pdf_file)
            size = os.path.getsize(pdf_file) / 1024
            print(f"✅ Generated: {pdf_file} ({size:.1f} KB)")
            return True
        except Exception as e:
            print(f"❌ Error saving PDF: {e}")
            return False
    
    def process_html_content(self, html_content):
        """Process HTML content and add to PDF"""
        
        # Parse HTML tags
        lines = html_content.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Check tag type
            if line.startswith('<h1'):
                self.add_heading(self.extract_text(line), level=1)
            elif line.startswith('<h2'):
                self.add_heading(self.extract_text(line), level=2)
            elif line.startswith('<h3'):
                self.add_heading(self.extract_text(line), level=3)
            elif line.startswith('<p'):
                self.add_paragraph(self.extract_text(line))
            elif line.startswith('<li'):
                self.add_list_item(self.extract_text(line))
            elif line.startswith('<code') or line.startswith('<pre'):
                self.add_code_block(self.extract_text(line))
            elif line.startswith('<table'):
                # Skip tables for now
                pass
            elif line.startswith('<ul') or line.startswith('<ol'):
                # Handled by <li> tags
                pass
    
    def extract_text(self, html_line):
        """Extract plain text from HTML"""
        # Remove HTML tags
        text = re.sub(r'<[^>]+>', '', html_line)
        # Decode HTML entities
        text = text.replace('&lt;', '<').replace('&gt;', '>').replace('&amp;', '&')
        # Replace Unicode characters with ASCII equivalents
        text = text.replace('•', '-').replace('✅', '[OK]').replace('❌', '[NO]')
        text = text.replace('🚀', '*').replace('✓', '[X]').replace('⚠️', '[!]')
        text = text.replace('ℓ', 'l')
        return text.strip()
    
    def add_heading(self, text, level=1):
        """Add heading to PDF"""
        sizes = {1: 18, 2: 14, 3: 12}
        
        self.pdf.ln(5)
        self.pdf.set_font('Helvetica', 'B', sizes.get(level, 10))
        self.pdf.multi_cell(0, 6, text, align='L')
        self.pdf.ln(2)
    
    def add_paragraph(self, text):
        """Add paragraph to PDF"""
        if not text:
            self.pdf.ln(3)
            return
        
        self.pdf.set_font('Helvetica', '', 11)
        self.pdf.multi_cell(0, 5, text, align='L')
        self.pdf.ln(2)
    
    def add_list_item(self, text):
        """Add list item to PDF"""
        self.pdf.set_font('Helvetica', '', 10)
        self.pdf.set_x(self.pdf.x + 5)
        self.pdf.multi_cell(0, 5, '- ' + text, align='L')
    
    def add_code_block(self, text):
        """Add code block to PDF"""
        self.pdf.ln(2)
        self.pdf.set_font('Courier', '', 9)
        self.pdf.set_fill_color(240, 240, 240)
        self.pdf.multi_cell(0, 4, text, align='L', fill=True)
        self.pdf.ln(2)


def main():
    os.chdir('/Users/sudhersonjeyakodi/Projects/python/ai-patient-assist')
    
    files = [
        ('DESIGN_DOCUMENT.md', 'DESIGN_DOCUMENT.pdf'),
        ('AGENT_TEACHING_GUIDE.md', 'AGENT_TEACHING_GUIDE.pdf'),
        ('README_DOCS.md', 'README_DOCS.pdf'),
    ]
    
    print("\n" + "="*70)
    print("🚀 Converting Markdown Documents to PDF with FPDF2")
    print("="*70)
    
    success = 0
    for md_file, pdf_file in files:
        if os.path.exists(md_file):
            converter = MarkdownToPDF()
            if converter.markdown_to_pdf(md_file, pdf_file):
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
