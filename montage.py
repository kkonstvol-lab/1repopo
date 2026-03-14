#!/usr/bin/env python3
"""
Видеомонтаж по YAML-монтажной карте.

Использование:
    python montage.py examples/demo.yaml
    python montage.py examples/demo.yaml --media-dir ./media --preview
"""

import argparse
import os
import sys
from pathlib import Path

import yaml
from moviepy import (
    AudioFileClip,
    CompositeVideoClip,
    TextClip,
    VideoFileClip,
    concatenate_videoclips,
)


def parse_timecode(tc: str) -> float:
    """Конвертирует таймкод HH:MM:SS или HH:MM:SS.ms в секунды."""
    parts = tc.strip().split(":")
    if len(parts) == 3:
        h, m, s = parts
        return int(h) * 3600 + int(m) * 60 + float(s)
    if len(parts) == 2:
        m, s = parts
        return int(m) * 60 + float(s)
    return float(parts[0])


def resolve_path(filename: str, media_dir: Path) -> str:
    """Разрешает путь к медиафайлу."""
    p = media_dir / filename
    if not p.exists():
        print(f"[ОШИБКА] Файл не найден: {p}", file=sys.stderr)
        sys.exit(1)
    return str(p)


def apply_text_overlay(clip, text_cfg: dict):
    """Накладывает текст на клип."""
    content = text_cfg["content"]
    font_size = text_cfg.get("font_size", 32)
    color = text_cfg.get("color", "white")
    position = text_cfg.get("position", "bottom")
    start = text_cfg.get("start", 0)
    duration = text_cfg.get("duration", clip.duration - start)

    pos_map = {
        "top": ("center", 50),
        "center": ("center", "center"),
        "bottom": ("center", clip.h - 80),
    }
    pos = pos_map.get(position, ("center", "center"))

    txt_clip = (
        TextClip(
            text=content,
            font_size=font_size,
            color=color,
            font="DejaVu-Sans",
        )
        .with_position(pos)
        .with_start(start)
        .with_duration(duration)
    )

    return CompositeVideoClip([clip, txt_clip])


def apply_transition(clip, transition_cfg: dict, is_last: bool = False):
    """Применяет переходы fade_in / fade_out / crossfade к клипу."""
    t_type = transition_cfg.get("type", "")
    dur = transition_cfg.get("duration", 1)

    if t_type == "fade_in":
        clip = clip.with_effects([
            __import__("moviepy").video.fx.FadeIn(dur),
        ])
    elif t_type == "fade_out" or is_last:
        clip = clip.with_effects([
            __import__("moviepy").video.fx.FadeOut(dur),
        ])
    # crossfade обрабатывается при склейке

    return clip


def build_clip(entry: dict, media_dir: Path, project_cfg: dict):
    """Собирает один клип из записи таймлайна."""
    filepath = resolve_path(entry["clip"], media_dir)
    t_in = parse_timecode(entry.get("in", "0"))
    t_out = parse_timecode(entry.get("out", "0"))

    clip = VideoFileClip(filepath).subclipped(t_in, t_out)

    # Скорость
    speed = entry.get("speed", 1.0)
    if speed != 1.0:
        clip = clip.with_speed_scaled(speed)

    # Аудио клипа
    audio_cfg = entry.get("audio", {})
    if audio_cfg.get("mute", False):
        clip = clip.without_audio()
    elif "volume" in audio_cfg:
        clip = clip.with_volume_scaled(audio_cfg["volume"])

    # Текстовый оверлей
    if "text" in entry:
        clip = apply_text_overlay(clip, entry["text"])

    # Переходы
    if "transition" in entry:
        clip = apply_transition(clip, entry["transition"])

    return clip


def build_video(config: dict, media_dir: Path, preview: bool = False):
    """Основной пайплайн: читает конфиг и собирает видео."""
    project = config.get("project", {})
    resolution = project.get("resolution", [1920, 1080])
    fps = project.get("fps", 30)
    output_path = project.get("output", "output/result.mp4")

    # Создаём папку для результата
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

    timeline = config.get("timeline", [])
    if not timeline:
        print("[ОШИБКА] Таймлайн пуст.", file=sys.stderr)
        sys.exit(1)

    print(f"Сборка: {project.get('name', 'Без названия')}")
    print(f"Клипов: {len(timeline)}")
    print(f"Разрешение: {resolution[0]}x{resolution[1]}, {fps} fps")
    print()

    # Собираем клипы
    clips = []
    crossfade_durations = []

    for i, entry in enumerate(timeline):
        print(f"  [{i+1}/{len(timeline)}] {entry['clip']}...")
        clip = build_clip(entry, media_dir, project)
        clips.append(clip)

        # Запоминаем длительность crossfade для склейки
        transition = entry.get("transition", {})
        if transition.get("type") == "crossfade" and i > 0:
            crossfade_durations.append(transition.get("duration", 1))
        else:
            crossfade_durations.append(0)

    # Склейка с учётом crossfade
    if any(d > 0 for d in crossfade_durations):
        # Применяем crossfade между соседними клипами
        padding = [-d for d in crossfade_durations]
        final = concatenate_videoclips(clips, padding=padding, method="compose")
    else:
        final = concatenate_videoclips(clips, method="compose")

    # Ресайз под целевое разрешение
    final = final.resized(resolution)

    # Фоновая музыка
    audio_cfg = config.get("audio", {})
    if audio_cfg.get("background"):
        bg_path = resolve_path(audio_cfg["background"], media_dir)
        bg_music = AudioFileClip(bg_path)
        bg_volume = audio_cfg.get("volume", 0.3)
        bg_music = bg_music.with_volume_scaled(bg_volume)

        fade_out = audio_cfg.get("fade_out", 0)
        if fade_out > 0:
            bg_music = bg_music.with_effects([
                __import__("moviepy").audio.fx.AudioFadeOut(fade_out),
            ])

        # Обрезаем музыку под длину видео
        if bg_music.duration > final.duration:
            bg_music = bg_music.subclipped(0, final.duration)

        if final.audio:
            from moviepy import CompositeAudioClip
            final = final.with_audio(
                CompositeAudioClip([final.audio, bg_music])
            )
        else:
            final = final.with_audio(bg_music)

    # Превью или рендер
    if preview:
        print("\nЗапуск превью...")
        final.preview(fps=fps)
    else:
        print(f"\nРендер → {output_path}")
        final.write_videofile(
            output_path,
            fps=fps,
            codec="libx264",
            audio_codec="aac",
            logger="bar",
        )
        print(f"\nГотово: {output_path}")

    # Закрываем клипы
    for c in clips:
        c.close()
    final.close()


def main():
    parser = argparse.ArgumentParser(
        description="Видеомонтаж по YAML-монтажной карте"
    )
    parser.add_argument(
        "card",
        help="Путь к YAML-файлу монтажной карты",
    )
    parser.add_argument(
        "--media-dir",
        default="media",
        help="Директория с медиафайлами (по умолчанию: media/)",
    )
    parser.add_argument(
        "--preview",
        action="store_true",
        help="Показать превью вместо рендера",
    )
    args = parser.parse_args()

    card_path = Path(args.card)
    if not card_path.exists():
        print(f"[ОШИБКА] Файл не найден: {card_path}", file=sys.stderr)
        sys.exit(1)

    with open(card_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    media_dir = Path(args.media_dir)
    build_video(config, media_dir, preview=args.preview)


if __name__ == "__main__":
    main()
