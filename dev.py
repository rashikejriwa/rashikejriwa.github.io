"""Serve the editable site locally with the original Three.js modules."""
import json
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory

root = Path(__file__).resolve().parent
bundle = json.loads((root / 'assets/index-ba0b1270.js.map').read_text())
with TemporaryDirectory() as folder:
    site = Path(folder)
    for name in ('src', 'textures', 'fonts'):
        (site / name).symlink_to(root / name)
    for path, code in zip(bundle['sources'], bundle['sourcesContent']):
        if path.startswith('../../node_modules/three/'):
            target = site / 'three' / Path(path).name
            target.parent.mkdir(exist_ok=True)
            target.write_text(code)
    handler = partial(SimpleHTTPRequestHandler, directory=folder)
    (site / 'index.html').symlink_to(root / 'src/index.html')
    with ThreadingHTTPServer(('127.0.0.1', 8000), handler) as server:
        print('Preview at http://127.0.0.1:8000/', flush=True)
        server.serve_forever()
