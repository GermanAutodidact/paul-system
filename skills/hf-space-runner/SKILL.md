---
name: hf-space-runner
description: "Sucht, inspiziert und führt beliebige Hugging Face Spaces (Gradio) aus — für Bildgenerierung, Bildbearbeitung, Audio, Video, 3D oder Text."
---

# Hugging Face Space Runner Skill

Mit diesem Skill kann der Agent automatisch den passenden Hugging Face Space für eine Aufgabe finden, dessen API-Schnittstelle analysieren und den Space mit Benutzereingaben oder Dateien ausführen.

## Workflow

### 1. Suchen nach Spaces
Nutze `huggingface_hub` in einem Python-Einzeiler oder Skript, um relevante Spaces zu finden:

```python
from huggingface_hub import HfApi
api = HfApi()
spaces = list(api.list_spaces(search="SUCHBEGRIFF", limit=5))
for s in spaces:
    print(s.id, s.likes)
```

### 2. API-Schnittstelle prüfen
Verwende `gradio_client`, um die Eingabe- und Ausgabe-Parameter des Spaces abzufragen:

```python
from gradio_client import Client
client = Client("SPACE_AUTHOR/SPACE_NAME")
client.view_api()
```

### 3. Ausführen & Ergebnis abrufen
Führe die Inferenz aus und speichere das Ergebnis (z.B. generiertes Bild, Audio oder bearbeitetes Dokument):

```python
from gradio_client import Client, handle_file

client = Client("SPACE_AUTHOR/SPACE_NAME")
result = client.predict(
    prompt="A futuristic neon city",
    api_name="/infer"
)
print("Ergebnis gespeichert unter:", result)
```

## Bekannte funktionierende Spaces:
- **Bildgenerierung:** `black-forest-labs/FLUX.1-schnell` (`/infer`)
- **Bildbearbeitung:** `timothybrooks/instruct-pix2pix`
- **Hintergrund entfernen:** `fancyfeast/rmbg-1.4`
- **Text-to-Speech:** `mrfakename/MMS-TTS`
- **Video:** `damo-vilab/modelscope-text-to-video-synthesis`
