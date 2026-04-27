import subprocess
import os
from pathlib import Path
import json
from datetime import datetime
from PIL import Image


files = []
def list_files(folder_path: str) -> list[Path]:
    for i in folder_path.iterdir():
        files.append(i)
    return files


def extract_frames(file: Path) -> int:

    input_file = file.absolute()
    output_dir = fr"{file.parent}\{file.stem}"
    input_name = file.stem

    os.makedirs(output_dir, exist_ok=True)

    subprocess.run([
        "ffmpeg",
        "-i", input_file,
        "-q:v", "1",
        f"{output_dir}/{input_name}_%04d.png"
    ], check=True)

    frames = list(Path(output_dir).glob(f"{input_name}_*.png"))

    return len(frames)


def dump_metadata(file: Path, frame_count: int, filmstrip: str, thumbnail: str) -> None:

    output_file = fr"{file.parent}\{file.stem}\metadata.json"

    metadata = {
        "name": file.stem,
        "created_at": datetime.now().isoformat(),
        "frame_count": frame_count,
        "filmstrip" : filmstrip,
        "thumbnail": thumbnail,
        "tag": None
    }

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)

    print(f"Métadonnées sauvegardées : {output_file}")
    
    return output_file


def select_frames(target: Path, frame_count: int) -> Path:
    name = target.stem
    selected_frames = []
    frame_selection = []

    if frame_count <= 10:
        for c in range(frame_count):
            selected_frames.append(c)

    else:
        selected_frames = [round(1 + i * (frame_count - 1) / 9) for i in range(10)]
    
    if selected_frames:
        for s in selected_frames:
            frame_selection.append(fr"{target.parent}\{target.stem}\{target.stem}_{str(s).zfill(4)}.png")

    return frame_selection


def create_filmstrip(folder_path: Path, sequence: list[str]) -> str:
    ref_frame = Image.open(sequence[0])
    ref_width = int(ref_frame.width * 0.5)
    ref_height = int(ref_frame.height * 0.5)

    filmstrip_name = f"{folder_path.parent}\{folder_path.stem}\{folder_path.stem}_filmstrip.webp"
    filmstrip_size = (ref_width * len(sequence), ref_height)
    filmstrip_image = Image.new("RGB", filmstrip_size)

    for count, frame_name in enumerate(sequence):
        frame = Image.open(frame_name).resize((ref_width, ref_height), Image.LANCZOS)
        pos = ref_width * count
        filmstrip_image.paste(frame, (pos, 0))
    
    filmstrip_image.save(filmstrip_name, format="WEBP", quality=95, subsampling=0)

    return filmstrip_name


def create_thumbnail(folder_path: Path, frame_selection: list[str]) -> str:
    pos = int(len(frame_selection)/2) 
    ref_thumbnail = Image.open(frame_selection[pos])

    thumbnail_name = f"{folder_path.parent}\{folder_path.stem}\{folder_path.stem}_thumbnail.webp"
    thumbnail_size = (ref_thumbnail.width, ref_thumbnail.height)

    thumbnail_image = Image.new("RGB", thumbnail_size)
    thumbnail_image.paste(ref_thumbnail, (0, 0))
    thumbnail_image.save(thumbnail_name)

    return thumbnail_name


folder_path = Path(r"D:\Videos\stockshot")

json_list = []
for f in list_files(folder_path):
    frame_count = extract_frames(f)
    frame_selection = select_frames(f, frame_count)
    filmstrip_name = create_filmstrip(f, frame_selection)
    thumbnail_name = create_thumbnail(f, frame_selection)
    json_file = dump_metadata(f, frame_count, filmstrip_name, thumbnail_name)
    json_list.append(json_file)

output_file = fr"{str(folder_path)}\metadata.json"

metadata = {
    "name": folder_path.name,
    "created_at": datetime.now().isoformat(),
    "metadata_list": json_list
}

with open(output_file, "w", encoding="utf-8") as f:
    json.dump(metadata, f, indent=2, ensure_ascii=False)
