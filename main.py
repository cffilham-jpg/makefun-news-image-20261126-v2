import os
from pathlib import Path
import shutil


source = Path(__file__).resolve().with_name("entry.png")
output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")).expanduser()
output_dir.mkdir(parents=True, exist_ok=True)
shutil.copyfile(source, output_dir / "entry.png")
