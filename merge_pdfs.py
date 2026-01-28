"""
合并多个 PDF 文件为一个文件
Usage:
    python merge_pdfs.py file1.pdf file2.pdf file3.pdf -o merged.pdf
    python merge_pdfs.py *.pdf -o all_merged.pdf
"""

import argparse
import os
import glob
import fitz  # PyMuPDF


def merge_pdfs(pdf_paths: list[str], output_path: str) -> None:
    """
    合并多个 PDF 文件
    
    Args:
        pdf_paths: PDF 文件路径列表
        output_path: 输出文件路径
    """
    if not pdf_paths:
        raise ValueError("No PDF files provided")
    
    # 验证所有文件存在
    for path in pdf_paths:
        if not os.path.exists(path):
            raise FileNotFoundError(f"PDF not found: {path}")
    
    # 创建空的 PDF
    merged = fitz.open()
    
    for pdf_path in pdf_paths:
        print(f"  Adding: {pdf_path}")
        with fitz.open(pdf_path) as doc:
            merged.insert_pdf(doc)
    
    # 确保输出目录存在
    output_dir = os.path.dirname(output_path)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
    
    merged.save(output_path)
    merged.close()
    
    print(f"\n✓ Merged {len(pdf_paths)} PDFs into: {output_path}")
    print(f"  Total pages: {fitz.open(output_path).page_count}")


def main():
    parser = argparse.ArgumentParser(
        description="Merge multiple PDF files into one",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python merge_pdfs.py file1.pdf file2.pdf -o merged.pdf
  python merge_pdfs.py *.pdf -o all_merged.pdf
  python merge_pdfs.py docs/*.pdf -o combined.pdf
        """
    )
    parser.add_argument(
        "pdfs",
        nargs="+",
        help="PDF files to merge (in order)"
    )
    parser.add_argument(
        "-o", "--output",
        type=str,
        default="merged_output.pdf",
        help="Output file path (default: merged_output.pdf)"
    )
    
    args = parser.parse_args()
    
    # 展开 glob 模式 (处理 *.pdf 等)
    pdf_files = []
    for pattern in args.pdfs:
        expanded = glob.glob(pattern)
        if expanded:
            pdf_files.extend(sorted(expanded))
        else:
            pdf_files.append(pattern)  # 保留原始路径，让后续验证报错
    
    # 去重并保持顺序
    seen = set()
    unique_pdfs = []
    for pdf in pdf_files:
        if pdf not in seen:
            seen.add(pdf)
            unique_pdfs.append(pdf)
    
    print(f"Merging {len(unique_pdfs)} PDF files...")
    merge_pdfs(unique_pdfs, args.output)


if __name__ == "__main__":
    main()

