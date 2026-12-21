from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import quote_plus
import json, os, subprocess, webbrowser, ctypes, datetime, pathlib, re, urllib.request, urllib.error

PORT = 8765
SCREEN_DIR = pathlib.Path.home() / "Pictures" / "NEXUS Screenshots"
conversation = []

def chrome_profiles():
    root = pathlib.Path(os.environ.get('LOCALAPPDATA', '')) / 'Google/Chrome/User Data'
    try:
        state = json.loads((root / 'Local State').read_text(encoding='utf-8'))
        return [(key, value.get('name', key)) for key, value in state.get('profile', {}).get('info_cache', {}).items()]
    except Exception:
        return [('Default', 'Default')]

def open_app(name):
    name = name.strip()
    if name.lower().startswith('chrome') or name.lower().startswith('google chrome'):
        profiles = chrome_profiles()
        m = re.search(r'(?:profile|account)\s+(.+)$', name, re.I)
        if not m:
            return 'Which Chrome profile should I open? Available profiles: ' + ', '.join(label for _, label in profiles) + '. Type: open Chrome profile followed by the profile name.'
        requested = m.group(1).strip().strip(' .')
        chosen = next(((folder, label) for folder, label in profiles if requested.lower() in (folder.lower(), label.lower())), None)
        if not chosen: return 'I could not find that Chrome profile. Available profiles: ' + ', '.join(label for _, label in profiles)
        exe = pathlib.Path(os.environ.get('PROGRAMFILES', 'C:/Program Files')) / 'Google/Chrome/Application/chrome.exe'
        if not exe.exists(): exe = pathlib.Path(os.environ.get('PROGRAMFILES(X86)', 'C:/Program Files (x86)')) / 'Google/Chrome/Application/chrome.exe'
        try:
            subprocess.Popen([str(exe), f'--profile-directory={chosen[0]}'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return f'Opening Chrome with the {chosen[1]} profile.'
        except Exception as e: return f'Could not open Chrome: {e}'
    known = {
        "notepad": "notepad.exe", "calculator": "calc.exe", "calc": "calc.exe",
        "paint": "mspaint.exe", "explorer": "explorer.exe", "file explorer": "explorer.exe",
        "command prompt": "cmd.exe", "cmd": "cmd.exe", "powershell": "powershell.exe",
        "settings": "ms-settings:", "task manager": "taskmgr.exe", "control panel": "control.exe",
        "word": "winword.exe", "excel": "excel.exe", "powerpoint": "powerpnt.exe",
        "vscode": "code", "visual studio code": "code", "chrome": "chrome", "edge": "msedge",
        "firefox": "firefox", "spotify": "spotify:", "discord": "discord:", "steam": "steam:"
    }
    target = known.get(name.lower(), name)
    try:
        if target.endswith(':') or target.startswith('ms-settings:'):
            os.startfile(target)
        else:
            subprocess.Popen(['cmd', '/c', 'start', '', target], shell=False,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return f"Opening {name}."
    except Exception:
        try:
            os.startfile(name)
            return f"Opening {name}."
        except Exception as e:
            return f"Couldn't open {name}. Try its exact app name. ({e})"

def handle(text):
    raw = text.strip(); s = raw.lower()
    s = re.sub(r'\b(kholo|khol|open karo|chalao|start karo)\b', 'open', s)
    s = re.sub(r'\b(screenshot lo|screen shot lo|photo lo)\b', 'take screenshot', s)
    if not raw: return {"reply": "Tell me what you'd like me to do."}
    if any(k in s for k in ['sleep pc','put the pc to sleep','make the pc sleep','sleep computer','hibernate','pc sleep','स्लीप मोड','पीसी सुला','कंप्यूटर सुला']):
        subprocess.Popen(['rundll32.exe','powrprof.dll,SetSuspendState','0,1,0'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return {"reply":"Putting this PC to sleep. Wake it with its power button, keyboard, mouse, or a configured wake timer."}
    if any(k in s for k in ['wake up','wake pc','wake computer','turn on pc','जगा दो','जगाओ']):
        return {"reply":"An app cannot wake a sleeping PC by voice. Use its power button, keyboard, or mouse if supported, or configure a Windows wake timer."}
    if any(k in s for k in ['screenshot', 'screen shot', 'capture screen', 'स्क्रीनशॉट', 'स्क्रीन शॉट']):
        SCREEN_DIR.mkdir(parents=True, exist_ok=True)
        stamp = datetime.datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        path = SCREEN_DIR / f"NEXUS_{stamp}.png"
        try:
            from PIL import ImageGrab
            ImageGrab.grab(all_screens=True).save(path)
        except ImportError:
            # Windows built-in PowerShell capture, no package needed.
            script = "$b=[System.Windows.Forms.SystemInformation]::VirtualScreen;$i=New-Object Drawing.Bitmap($b.Width,$b.Height);$g=[Drawing.Graphics]::FromImage($i);$g.CopyFromScreen($b.Left,$b.Top,0,0,$i.Size);$i.Save('" + str(path).replace("'", "''") + "');$g.Dispose();$i.Dispose()"
            subprocess.run(['powershell', '-NoProfile', '-Command', 'Add-Type -AssemblyName System.Windows.Forms;Add-Type -AssemblyName System.Drawing;' + script], check=True, creationflags=0x08000000)
        return {"reply": f"Screenshot saved: {path}", "path": str(path)}
    match = re.search(r'(?:open|launch|start|खोलो|खोलना)\s+(.+)', raw, re.I)
    if match:
        target = match.group(1).strip().strip(' .')
        file_path = pathlib.Path(os.path.expandvars(os.path.expanduser(target.strip('"'))))
        if file_path.exists():
            os.startfile(str(file_path)); return {"reply": f"Opening {file_path.name}."}
        return {"reply": open_app(target)}
    if any(k in s for k in ['youtube', 'यूट्यूब', 'वीडियो', 'video']):
        q = re.sub(r'(?i)\b(open|play|start|youtube|on youtube|video|यूट्यूब|पर|चलाओ|चलाना)\b', ' ', raw)
        q = ' '.join(q.split()).strip() or 'YouTube'
        url = 'https://www.youtube.com/results?search_query=' + quote_plus(q)
        webbrowser.open(url)
        return {"reply": f"Opening YouTube results for: {q}"}
    if s in ['help', 'what can you do', 'मदद']:
        return {"reply": "Try: open Notepad · open a file path · take a screenshot · play lo-fi on YouTube. You can type or use the mic in English or Hindi."}
    if 'chrome' in s or 'google chrome' in s:
        profiles = chrome_profiles()
        m = re.search(r'(?:profile|account)\s+(.+)$', raw, re.I)
        if m:
            requested = m.group(1).strip().strip(' .')
            chosen = next(((folder, name) for folder, name in profiles if requested.lower() in (folder.lower(), name.lower())), None)
            if chosen:
                exe = pathlib.Path(os.environ.get('PROGRAMFILES', 'C:/Program Files')) / 'Google/Chrome/Application/chrome.exe'
                if not exe.exists(): exe = pathlib.Path(os.environ.get('PROGRAMFILES(X86)', 'C:/Program Files (x86)')) / 'Google/Chrome/Application/chrome.exe'
                subprocess.Popen([str(exe), f'--profile-directory={chosen[0]}'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return {"reply": f"Opening Chrome with the {chosen[1]} profile."}
        names = ', '.join(name for _, name in profiles) or 'Default'
        return {"reply": f"Which Chrome profile should I open? Available profiles: {names}. Type: open Chrome profile followed by the profile name."}
    # Keep general conversation on the user's local Ollama service.
    conversation.append({"role":"user", "content":raw})
    del conversation[:-20]
    payload = json.dumps({"model":os.environ.get('NEXUS_MODEL','llama3.1:8b'), "stream":False, "messages":[{"role":"system","content":"You are NEXUS, a capable personal assistant. Reply naturally in the user's language, including Hinglish (Hindi-English mix). Be concise unless detail is useful. Never claim certainty when unsure; your knowledge may be incomplete or outdated."}]+conversation}).encode()
    req = urllib.request.Request(os.environ.get('OLLAMA_URL','http://127.0.0.1:11434')+'/api/chat', data=payload, headers={"Content-Type":"application/json"})
    try:
        with urllib.request.urlopen(req, timeout=180) as response: data=json.loads(response.read())
        answer=data['message']['content'].strip()
        conversation.append({"role":"assistant","content":answer})
        return {"reply":answer, "speak":True}
    except Exception as e:
        conversation.pop()
        message = str(e)
        if isinstance(e, urllib.error.URLError):
            message = 'Ollama is not responding. Start Ollama and make sure the selected model is installed.'
        elif '404' in message:
            message = 'This Ollama model is missing. Pull it with: ollama pull ' + os.environ.get('NEXUS_MODEL','llama3.1:8b')
        return {"reply":f"Local AI unavailable: {message}", "speak":True}

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_): pass
    def do_OPTIONS(self):
        self.send_response(204); self.send_header('Access-Control-Allow-Origin','*'); self.send_header('Access-Control-Allow-Headers','Content-Type'); self.end_headers()
    def do_POST(self):
        if self.path != '/command': self.send_error(404); return
        try:
            data = json.loads(self.rfile.read(int(self.headers.get('Content-Length',0))))
            result = handle(str(data.get('command','')))
            result.setdefault('speak', True)
            body = json.dumps(result, ensure_ascii=False).encode()
            self.send_response(200); self.send_header('Content-Type','application/json; charset=utf-8'); self.send_header('Access-Control-Allow-Origin','*'); self.send_header('Content-Length',str(len(body))); self.end_headers(); self.wfile.write(body)
        except Exception as e:
            body = json.dumps({"reply":f"That task failed: {e}"}, ensure_ascii=False).encode()
            self.send_response(500); self.send_header('Content-Type','application/json; charset=utf-8'); self.send_header('Access-Control-Allow-Origin','*'); self.end_headers(); self.wfile.write(body)

if __name__ == '__main__':
    ThreadingHTTPServer(('127.0.0.1', PORT), Handler).serve_forever()
