import json
import subprocess
import sys
import unittest
from base64 import b64decode
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile


READER = Path(__file__).resolve().parents[1] / "scripts" / "read_pptx.py"
P = "http://schemas.openxmlformats.org/presentationml/2006/main"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
RELS = "http://schemas.openxmlformats.org/package/2006/relationships"

# Distinct 1x1 PNGs let the test detect unwanted files even with content deduplication.
SHARED = b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAAAAAA6fptVAAAACklEQVR4nGNgAAAAAgABSK+kcQAAAABJRU5ErkJggg==")
HIDDEN = b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAAAAAA6fptVAAAACklEQVR4nGNoAAAAggCBd81ytgAAAABJRU5ErkJggg==")
UNUSED = b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAAAAAA6fptVAAAACklEQVR4nGP4DwABAQEAsTj2FAAAAABJRU5ErkJggg==")


def make_deck(path):
    with ZipFile(path, "w") as deck:
        ids, rels = [], []
        for n, name in enumerate(("shared", "shared", "hidden"), 1):
            ids.append(f'<p:sldId id="{255+n}" r:id="s{n}"/>')
            rels.append(f'<Relationship Id="s{n}" Type="{R}/slide" Target="slides/slide{n}.xml"/>')
            deck.writestr(f"ppt/slides/slide{n}.xml", f"""
                <p:sld xmlns:p="{P}" xmlns:a="{A}" xmlns:r="{R}" show="{int(n != 3)}">
                  <p:cSld><p:spTree>
                    <p:pic><p:blipFill><a:blip r:embed="pic"/></p:blipFill></p:pic>
                    <p:pic><p:blipFill><a:blip r:link="link"/></p:blipFill></p:pic>
                  </p:spTree></p:cSld>
                </p:sld>""")
            deck.writestr(f"ppt/slides/_rels/slide{n}.xml.rels", f"""
                <Relationships xmlns="{RELS}">
                  <Relationship Id="pic" Type="{R}/image" Target="../media/{name}.png"/>
                  <Relationship Id="unused" Type="{R}/image" Target="../media/unused.png"/>
                  <Relationship Id="link" Type="{R}/image" TargetMode="External"
                                Target="https://example.invalid/external.png"/>
                </Relationships>""")
        deck.writestr("ppt/presentation.xml", f'<p:presentation xmlns:p="{P}" xmlns:r="{R}">'
                      f'<p:sldIdLst>{"".join(ids)}</p:sldIdLst></p:presentation>')
        deck.writestr("ppt/_rels/presentation.xml.rels",
                      f'<Relationships xmlns="{RELS}">{"".join(rels)}</Relationships>')
        deck.writestr("ppt/media/shared.png", SHARED)
        deck.writestr("ppt/media/hidden.png", HIDDEN)
        deck.writestr("ppt/media/unused.png", UNUSED)


class ReadPptxTest(unittest.TestCase):
    def test_image_export_is_optional_and_reuses_visible_pictures(self):
        with TemporaryDirectory() as tmp:
            source = Path(tmp) / "sample.pptx"
            images = Path(tmp) / "extracted images"
            make_deck(source)
            original = source.read_bytes()
            command = [sys.executable, READER, source]
            plain = json.loads(subprocess.check_output(command, cwd=tmp))
            self.assertTrue(all("image_files" not in slide for slide in plain))
            self.assertEqual(list(Path(tmp).iterdir()), [source])
            self.assertEqual(plain[0]["embedded_images"], ["ppt/media/shared.png"])
            self.assertEqual(plain[2]["embedded_images"], ["ppt/media/hidden.png"])

            command.extend(["--images-dir", images])
            slides = json.loads(subprocess.check_output(command, cwd=tmp))
            self.assertEqual(json.loads(subprocess.check_output(command, cwd=tmp)), slides)
            first, second, hidden = [slide.pop("image_files") for slide in slides]
            self.assertEqual(slides, plain)
            self.assertEqual(list(first), ["ppt/media/shared.png"])
            self.assertEqual(second, first)
            self.assertEqual(hidden, {})
            picture = Path(first["ppt/media/shared.png"])
            self.assertEqual([p for p in images.rglob("*") if p.is_file()], [picture])
            self.assertEqual(picture.read_bytes(), SHARED)

            picture.write_bytes(b"edited")
            result = subprocess.run(command, cwd=tmp, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(picture.read_bytes(), b"edited")
            self.assertEqual(source.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
