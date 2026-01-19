import os
from datetime import datetime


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


def save_blog_as_markdown(blog_text: str, file_name: str = None):
    """
    Saves the generated blog content into a Markdown (.md) file.
    Intended for temporary/testing use only.
    Automatically appends suffix if file already exists.
    """

    output_dir = "output"
    os.makedirs(output_dir, exist_ok=True)

    if not file_name:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_name = f"blog_preview_{timestamp}.md"

    file_path = get_unique_path(output_dir, file_name)

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(blog_text.strip())
        f.write("\n")

    return file_path
