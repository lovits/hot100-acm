"""One local clangd session for the active C/C++ draft."""
import json
import os
import queue
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path


class ClangdSession:
    def __init__(self):
        self.lock = threading.Lock()
        self.process = None
        self.messages = queue.Queue()
        self.counter = 0
        self.uri = None
        self.document = None
        self.version = 0
        self.directory = tempfile.TemporaryDirectory(prefix='hot100-clangd-')

    def _send(self, message):
        data = json.dumps(message, ensure_ascii=False).encode('utf-8')
        self.process.stdin.write(('Content-Length: %d\r\n\r\n' % len(data)).encode('ascii') + data)
        self.process.stdin.flush()

    def _read(self, process, messages):
        try:
            while process.poll() is None:
                headers = {}
                while True:
                    line = process.stdout.readline()
                    if not line:
                        return
                    if line == b'\r\n':
                        break
                    key, value = line.decode('ascii').split(':', 1)
                    headers[key.lower()] = value.strip()
                length = int(headers['content-length'])
                data = bytearray()
                while len(data) < length:
                    chunk = process.stdout.read(length - len(data))
                    if not chunk:
                        return
                    data.extend(chunk)
                messages.put(json.loads(data))
        except (OSError, ValueError, KeyError):
            return

    def _request(self, method, params, timeout=15):
        self.counter += 1
        request_id = self.counter
        self._send({'jsonrpc': '2.0', 'id': request_id, 'method': method, 'params': params})
        deadline = time.monotonic() + timeout
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError('代码提示服务响应超时')
            try:
                msg = self.messages.get(timeout=remaining)
            except queue.Empty as exc:
                raise TimeoutError('代码提示服务响应超时') from exc
            if msg.get('id') == request_id:
                if 'error' in msg:
                    raise RuntimeError('代码提示服务请求失败')
                return msg.get('result')
            if 'id' in msg and 'method' in msg:
                self._send({'jsonrpc': '2.0', 'id': msg['id'], 'result': None})

    def _notify(self, method, params):
        self._send({'jsonrpc': '2.0', 'method': method, 'params': params})

    def _start(self):
        bundled = Path(__file__).resolve().parent / 'clangd' / 'bin' / ('clangd.exe' if os.name == 'nt' else 'clangd')
        executable = str(bundled) if bundled.is_file() else shutil.which('clangd')
        if not executable:
            raise FileNotFoundError('未找到 clangd，请安装 C/C++ 语言服务')
        arguments = [executable, '--background-index=0', '--clang-tidy=0', '--log=error', '-j=1']
        if sys.platform == 'darwin':
            # Match the judge's include path for the bundled bits/stdc++.h.
            headers = Path(__file__).resolve().parent / 'include'
            (Path(self.directory.name) / 'compile_flags.txt').write_text(f'-I\n{headers}\n', encoding='utf-8')
        elif sys.platform == 'win32':
            search = os.environ.get('PATH', '')
            try:
                import winreg
                for hive, key in ((winreg.HKEY_CURRENT_USER, r'Environment'),
                                  (winreg.HKEY_LOCAL_MACHINE, r'SYSTEM\CurrentControlSet\Control\Session Manager\Environment')):
                    try:
                        with winreg.OpenKey(hive, key) as handle:
                            search += os.pathsep + os.path.expandvars(winreg.QueryValueEx(handle, 'Path')[0])
                    except OSError:
                        pass
            except ImportError:
                pass
            directories = os.environ.get('HOT100_COMPILER_DIR', '') + os.pathsep + search
            compilers = {lang: shutil.which(name, path=directories) for lang, name in (('cpp', 'g++'), ('c', 'gcc'))}
            found = [p for p in compilers.values() if p]
            if found:
                arguments.append('--query-driver=' + ','.join(found))
                commands = []
                for lang, compiler in compilers.items():
                    if compiler:
                        source = Path(self.directory.name) / ('current.' + lang)
                        commands.append({'directory': self.directory.name, 'file': str(source),
                                         'arguments': [compiler, '-std=c++17' if lang == 'cpp' else '-std=c11', '-c', str(source)]})
                (Path(self.directory.name) / 'compile_commands.json').write_text(json.dumps(commands), encoding='utf-8')
        self.messages = queue.Queue()
        self.process = subprocess.Popen(arguments,
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        threading.Thread(target=self._read, args=(self.process, self.messages), daemon=True).start()
        self._request('initialize', {'processId': None, 'rootUri': None, 'capabilities': {
            'general': {'positionEncodings': ['utf-16']},
            'textDocument': {'completion': {'completionItem': {'snippetSupport': False}},
                             'signatureHelp': {'signatureInformation': {'documentationFormat': ['plaintext']}}}}})
        self._notify('initialized', {})
        self.uri = self.document = None
        self.version = 0

    def query(self, code, language, document, line, character, kind):
        if not isinstance(code, str) or len(code.encode('utf-8')) > 256 * 1024:
            raise ValueError('代码过长')
        if language not in ('cpp', 'c') or kind not in ('completion', 'signature'):
            raise ValueError('不支持的提示类型')
        if not isinstance(document, str) or len(document) > 180:
            raise ValueError('题目标识无效')
        if type(line) is not int or type(character) is not int or min(line, character) < 0:
            raise ValueError('光标位置无效')
        lines = code.split('\n')
        if line >= len(lines) or character > len(lines[line].encode('utf-16-le')) // 2:
            raise ValueError('光标位置无效')
        with self.lock:
            try:
                if self.process is None or self.process.poll() is not None:
                    self._start()
                identity = (document, language)
                if self.document != identity:
                    if self.uri:
                        self._notify('textDocument/didClose', {'textDocument': {'uri': self.uri}})
                    self.uri = (Path(self.directory.name) / ('current.' + ('cpp' if language == 'cpp' else 'c'))).as_uri()
                    self.document = identity
                    self.version = 1
                    self._notify('textDocument/didOpen', {'textDocument': {'uri': self.uri, 'languageId': language, 'version': self.version, 'text': code}})
                elif getattr(self, 'code', None) != code:
                    self.version += 1
                    self._notify('textDocument/didChange', {'textDocument': {'uri': self.uri, 'version': self.version}, 'contentChanges': [{'text': code}]})
                self.code = code
                # Wait for the first semantic parse rather than returning clangd's lexical fallback.
                if self.version == 1:
                    self._request('textDocument/documentSymbol', {'textDocument': {'uri': self.uri}})
                method = 'textDocument/completion' if kind == 'completion' else 'textDocument/signatureHelp'
                params = {'textDocument': {'uri': self.uri}, 'position': {'line': line, 'character': character}}
                result = self._request(method, params)
                if kind == 'completion' and self.version == 1 and isinstance(result, dict) and not result.get('items'):
                    # clangd indexes headers asynchronously after the first parse.
                    time.sleep(0.7)
                    result = self._request(method, params)
                return result
            except (OSError, TimeoutError, RuntimeError):
                self._stop_process()
                raise

    def _stop_process(self):
        if self.process is not None:
            self.process.kill()
            self.process.wait(timeout=3)
            self.process.stdin.close()
            self.process.stdout.close()
            self.process = None

    def close(self):
        with self.lock:
            self._stop_process()
            self.directory.cleanup()
