from docx import Document
from docx.shared import Pt
import re
import os


def get_unique_path(directory: str, filename: str) -> str:
    """
    Returns a unique file path by appending _1, _2, etc. if needed.
    """
    base, ext = os.path.splitext(filename)
    counter = 1
    path = os.path.join(directory, filename)

    while os.path.exists(path):
        path = os.path.join(directory, f"{base}_{counter}{ext}")
        counter += 1

    return path


def save_blog_as_docx(blog_text: str, file_name: str):
    """
    Saves the generated blog content into a properly formatted DOCX file.
    Automatically appends suffix if file already exists.
    """

    document = Document()

    # Basic font setup
    style = document.styles["Normal"]
    font = style.font
    font.name = "Calibri"
    font.size = Pt(11)

    lines = blog_text.split("\n")

    for line in lines:
        line = line.strip()
        if not line:
            document.add_paragraph("")
            continue

        # Detect headings
        if re.match(r"^#\s+", line):
            document.add_heading(line.replace("#", "").strip(), level=1)

        elif re.match(r"^##\s+", line):
            document.add_heading(line.replace("##", "").strip(), level=2)

        elif re.match(r"^###\s+", line):
            document.add_heading(line.replace("###", "").strip(), level=3)

        # Bullet points
        elif line.startswith("- "):
            document.add_paragraph(
                line.replace("- ", "").strip(),
                style="List Bullet"
            )

        # Meta title / description
        elif line.lower().startswith("meta title"):
            p = document.add_paragraph(line)
            p.runs[0].bold = True

        elif line.lower().startswith("meta description"):
            p = document.add_paragraph(line)
            p.runs[0].italic = True

        # Normal paragraph
        else:
            document.add_paragraph(line)

    # Save file safely
    output_dir = "output"
    os.makedirs(output_dir, exist_ok=True)

    path = get_unique_path(output_dir, file_name)
    document.save(path)

    return path
