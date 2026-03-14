# Claude Code

General-purpose repository for experiments and projects with Claude Code.

## Видеомонтаж по YAML-карте

Автоматическая сборка видео по монтажной карте в формате YAML.

### Установка

```bash
pip install -r requirements.txt
```

Также необходим **FFmpeg** в системе:
```bash
# Ubuntu/Debian
sudo apt install ffmpeg

# macOS
brew install ffmpeg
```

### Использование

1. Положите исходные видео/аудио файлы в папку `media/`
2. Создайте монтажную карту (см. `examples/demo.yaml`)
3. Запустите сборку:

```bash
python montage.py examples/demo.yaml
```

Опции:
```bash
python montage.py card.yaml --media-dir ./my_media   # указать папку с медиа
python montage.py card.yaml --preview                 # превью без рендера
```

### Структура монтажной карты

```yaml
project:
  name: "Название"
  resolution: [1920, 1080]
  fps: 30
  output: "output/result.mp4"

audio:
  background: "music/bg.mp3"   # фоновая музыка
  volume: 0.3

timeline:
  - clip: "file.mp4"
    in: "00:00:00"             # начало фрагмента
    out: "00:00:10"            # конец фрагмента
    speed: 1.0                 # скорость
    audio:
      volume: 1.0              # громкость
      mute: false              # отключить звук
    text:
      content: "Титр"
      position: bottom         # top | center | bottom
      font_size: 36
      duration: 4
    transition:
      type: fade_in            # fade_in | fade_out | crossfade
      duration: 1
```

### Структура проекта

```
├── montage.py           # основной скрипт
├── examples/
│   └── demo.yaml        # пример монтажной карты
├── media/               # исходные медиафайлы
├── output/              # результат рендера
└── requirements.txt
```
