# NEXUS v1

Windows personal desktop assistant with English/Hindi voice input, app/file launching, screenshots, and YouTube search opening.

## Run

1. Install Node.js and Python 3.
2. In this folder run `npm install`.
3. Start with `npm start`.

NEXUS uses local Ollama for conversation. Ollama must be running with `llama3.1:8b` installed (already detected on this PC). Optional: set `NEXUS_MODEL` or `OLLAMA_URL`. Chat stays on the local machine. Spoken replies use a lower pitch and slower pace; the installed Windows voice still controls the available voice character.

Voice recognition uses the Chromium browser speech service and needs a microphone. Screenshot capture uses Pillow if installed; otherwise it uses Windows PowerShell. Screenshots are saved under `Pictures\NEXUS Screenshots`.

## Example commands

- `Open Notepad` / `खोलो Notepad`
- `Open C:\Users\me\Documents\notes.txt`
- `Take a screenshot` / `स्क्रीनशॉट लो`
- `Play lo-fi music on YouTube`

NEXUS v1 opens YouTube search results. Picking the exact video remains a browser action.
