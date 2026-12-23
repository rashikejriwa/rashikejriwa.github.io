"""Embed the Cycles camera texture for the file:// preview, without an HTTP server."""
from pathlib import Path
from base64 import b64encode
base=Path(__file__).resolve().parent
texture=b64encode((base/'ellicott.png').read_bytes()).decode('ascii')
(base.parent/'world'/'ellicott-light.js').write_text(
    'const ellicottLight="data:image/png;base64,'+texture+'";\n')
