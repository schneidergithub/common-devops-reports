#!/usr/bin/env python3
"""Generate configured WebP variants without changing or cropping original art.

Optional authoring dependency: Pillow. CI validates committed variants and their
reviewed hashes; it does not regenerate lossy images in a different environment.
"""
import argparse
import json
from pathlib import Path

from build_issue import ROOT, validate
from export_issue import local_asset


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    args = parser.parse_args()
    from PIL import Image
    data = json.loads(args.source.read_text())
    validate(data)
    for story in data['stories']:
        image = story.get('figure', {})
        if not image.get('web_sources'):
            continue
        original = local_asset(data['issue'], image['src'])
        with Image.open(original) as source:
            for variant in image['web_sources']:
                output = (ROOT / 'reports' / data['issue'] / variant['src']).resolve()
                if not output.is_relative_to(original.parent) or output == original:
                    raise ValueError('Derivatives must remain beside the original artwork')
                width = variant['width']
                if width > source.width:
                    raise ValueError('Do not upscale approved artwork')
                resized = source.resize((width, round(source.height * width / source.width)), Image.Resampling.LANCZOS)
                resized.save(output, format='WEBP', quality=85, method=6)
                print(output.relative_to(ROOT))


if __name__ == '__main__':
    main()
