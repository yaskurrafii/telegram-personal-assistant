import re


def markdown_to_telegram_html(text: str) -> str:
    """Convert standard markdown from Gemini into Telegram-supported HTML."""

    # Escape HTML entities first (before we add our own HTML tags)
    text = text.replace("&", "&amp;")
    text = text.replace("<", "&lt;")
    text = text.replace(">", "&gt;")

    # Fenced code blocks: ```lang\n...\n```
    text = re.sub(
        r"```(?:\w*)\n(.*?)```",
        r"<pre>\1</pre>",
        text,
        flags=re.DOTALL,
    )

    # Inline code: `...`
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)

    # Headers: ### text, ## text, # text → bold line
    text = re.sub(r"^#{1,6}\s+(.+)$", r"<b>\1</b>", text, flags=re.MULTILINE)

    # Bold + italic: ***text*** or ___text___
    text = re.sub(r"\*{3}(.+?)\*{3}", r"<b><i>\1</i></b>", text)
    text = re.sub(r"_{3}(.+?)_{3}", r"<b><i>\1</i></b>", text)

    # Bold: **text** or __text__
    text = re.sub(r"\*{2}(.+?)\*{2}", r"<b>\1</b>", text)
    text = re.sub(r"_{2}(.+?)_{2}", r"<b>\1</b>", text)

    # Italic: *text* or _text_ (single, not inside words)
    text = re.sub(r"(?<!\w)\*([^*]+?)\*(?!\w)", r"<i>\1</i>", text)
    text = re.sub(r"(?<!\w)_([^_]+?)_(?!\w)", r"<i>\1</i>", text)

    # Strikethrough: ~~text~~
    text = re.sub(r"~~(.+?)~~", r"<s>\1</s>", text)

    # Links: [text](url)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', text)

    # Horizontal rules: --- or *** or ___ → just a line
    text = re.sub(r"^[\s]*([-*_]){3,}\s*$", "—" * 20, text, flags=re.MULTILINE)

    # Unordered list markers: - item or * item → bullet
    text = re.sub(r"^(\s*)[*\-]\s+", r"\1• ", text, flags=re.MULTILINE)

    # Ordered list: keep as-is (1. 2. 3. already looks fine)

    # Blockquotes: > text (Telegram supports <blockquote> in newer clients)
    text = re.sub(
        r"^(?:&gt;)\s?(.+)$", r"<blockquote>\1</blockquote>", text, flags=re.MULTILINE
    )
    # Merge consecutive blockquotes
    text = re.sub(r"</blockquote>\n<blockquote>", "\n", text)

    return text.strip()
