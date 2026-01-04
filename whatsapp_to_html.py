#!/usr/bin/env python3
import re
import sys
import pathlib

if len(sys.argv) < 2:
    print("Usage: python3 whatsapp_to_html.py _chat.txt")
    sys.exit(1)

txt_path = pathlib.Path(sys.argv[1])
if not txt_path.exists():
    print("Error: File not found:", txt_path)
    sys.exit(1)

raw = txt_path.read_text(encoding="utf-8", errors="ignore")

# ---------------------------------------------------------
# STEP 1 — Wrap each line in <p>...</p>
lines = raw.split("\n")
raw = "\n".join(f"<p>{line}</p>" for line in lines)

# ---------------------------------------------------------
# STEP 2 — Convert images into embeds
raw = re.sub(
    r"<attached:\s*([^>]+\.(?i:(?:jpe?g|png|webp)))>",
    r'<img src="\1" alt="attachment" style="max-width:100%; height:auto; border-radius:6px;">',
    raw
)

# ---------------------------------------------------------
# STEP 3 — Convert videos into embeds
raw = re.sub(
    r"<attached:\s*([^>]+\.mp4)>",
    (
        r'<video controls style="max-width:100%; border-radius:6px;">'
        r'<source src="\1" type="video/mp4">'
        r'Your browser does not support the video tag.</video>'
    ),
    raw
)

# ---------------------------------------------------------
# STEP 4 — Convert all other attachments
raw = re.sub(
    r"<attached:\s*([^>]+)>",
    r'<a href="\1" target="_blank">Download \1</a>',
    raw
)

# ---------------------------------------------------------
# STEP 5 — Make URLs clickable safely (protect existing href/src first)
def linkify_safe(text):
    protected = []

    # Protect href/src URLs
    def protect(m):
        url = m.group(2)
        token = f"__URL_PROTECTED_{len(protected)}__"
        protected.append(url)
        return f'{m.group(1)}="{token}"'

    text = re.sub(r'(href|src)="([^"]+)"', protect, text)

    # Convert remaining plain URLs
    text = re.sub(
        r'(https?://[^\s<]+)',
        r'<a href="\1" target="_blank">\1</a>',
        text
    )

    # Restore protected URLs
    for i, url in enumerate(protected):
        token = f"__URL_PROTECTED_{i}__"
        text = text.replace(token, url)

    return text

raw = linkify_safe(raw)

# ---------------------------------------------------------
# STEP 6 — Format timestamps (regex from your markdown)
raw = re.sub(
    r"\[(\d{1,2}/\d{1,2}/\d{2,4},\s*\d{1,2}:\d{2}(?::\d{2})?(?:\s*(?:AM|PM))?)\]",
    r'<span class="timestamp">[\1]</span>',
    raw
)

# ---------------------------------------------------------
# INSERT CHAT CONTENT INTO YOUR TEMPLATE
# Use placeholders so JS template literals (${...}) remain intact.
HTML_TEMPLATE = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>__TITLE__</title>
<style>
  body {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    background: #ece5dd;
    margin: 0; padding: 20px;
  }
  .chat-container {
    max-width: 800px;
    margin: auto;
    background: #fff;
    border-radius: 10px;
    padding: 20px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.2);
  }
  p {
    margin: 0.4em 0;
    padding: 8px 12px;
    border-radius: 8px;
    background: #fdfdfd;
  }
  a { color: #075E54; text-decoration: none; }
  a:hover { text-decoration: underline; }

  h1, h2 {
    margin-top: 2em;
    color: #075E54;
  }

  h1 {font-size: 1.2em;}
  h2 {font-size: 1em;}

  .timestamp {
   color: #999;
   font-size: 0.85em;
   margin-right: 6px;
   font-family: monospace;
 }
</style>
</head>
<body>
<div class="chat-container">
<h2 a name="chats"> Chats </h2>

__CHAT__

</div>

<script>
document.addEventListener("DOMContentLoaded", () => {
  const chatContainer = document.querySelector(".chat-container");

  // ---- 1. Table of Contents ----
  const toc = document.createElement("div");
  toc.innerHTML = `
    <h1 id="pagetitle" name="pagetitle"></h1>
    <ul>
      <li><a href="#chats">Chats</a></li>
      <li><a href="#links">Links</a></li>
      <li><a href="#media">Media</a></li>
      <li><a href="#attachments">Other Attachments</a></li>
    </ul>
  `;
  chatContainer.prepend(toc);
  chatContainer.setAttribute("id", "chats");

  // ---- 2. Links Section ----
  const links = [...chatContainer.querySelectorAll("a[href^='http']")].map(a => a.href);
  const uniqueLinks = [...new Set(links)].sort();
  if (uniqueLinks.length > 0) {
    const linksSection = document.createElement("div");
    linksSection.classList.add("links-list");
    linksSection.setAttribute("id", "links");
    linksSection.innerHTML = `
      <h1>Links</h1>
      <ol>
        ${uniqueLinks.map(url => `<li><a href="${url}" target="_blank">${url}</a></li>`).join("")}
      </ol>
    `;
    chatContainer.appendChild(linksSection);
  }

  // ---- 3. Media Section ----
  const images = [...chatContainer.querySelectorAll("img")];
  const videos = [...chatContainer.querySelectorAll("video")];
  if (images.length || videos.length) {
    const mediaSection = document.createElement("div");
    mediaSection.setAttribute("id", "media");
    mediaSection.innerHTML = "<h1>Media</h1>";

    const grid = document.createElement("div");
    grid.style.display = "grid";
    grid.style.gridTemplateColumns = "repeat(auto-fill, minmax(150px, 1fr))";
    grid.style.gap = "10px";

    images.forEach(img => {
      const clone = img.cloneNode(true);
      clone.style.width = "100%";
      clone.style.height = "150px";
      clone.style.objectFit = "cover";
      grid.appendChild(clone);
    });

    videos.forEach(video => {
      const clone = video.cloneNode(true);
      clone.style.width = "100%";
      clone.style.height = "150px";
      clone.style.objectFit = "cover";
      grid.appendChild(clone);
    });

    mediaSection.appendChild(grid);
    chatContainer.appendChild(mediaSection);
  }

  // ---- 4. Other Attachments Section ----
  const others = [...chatContainer.querySelectorAll("a[href$='.pdf'], a[href$='.docx'], a[href$='.zip'], a[href$='.txt']")];
  if (others.length) {
    const attSection = document.createElement("div");
    attSection.setAttribute("id", "attachments");
    attSection.innerHTML = "<h1>Other Attachments</h1><ul>" +
      others.map(a => `<li><a href="${a.href}" target="_blank">${a.textContent}</a></li>`).join("") +
      "</ul>";
    chatContainer.appendChild(attSection);
  }

  // ---- 5. Display title ----
  const docTitle = document.title;
  const element = document.getElementById("pagetitle");
  element.innerHTML = docTitle;

});
</script>
</body>
</html>
"""

# Replace placeholders with actual content (safe; raw already contains HTML tags)
final_html = HTML_TEMPLATE.replace("__TITLE__", txt_path.stem).replace("__CHAT__", raw)

# Write output
html_path = txt_path.with_suffix(".html")
html_path.write_text(final_html, encoding="utf-8")

print(f"✔ Done! Created: {html_path}")
