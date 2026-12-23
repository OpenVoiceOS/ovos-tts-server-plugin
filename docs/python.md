# Use from Python

<!-- agent-hint
covers: how to call the plugin from a program, its signatures and its entry points
source: ovos_tts_plugin_server/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: requests.md, ../README.md
-->

This page is for a developer who calls the plugin from a program.

## Call the class

Give the configuration keys in `config`. The class does not read its section of `mycroft.conf`. A `config` without `host` sends the text to a public server.

```python
from ovos_tts_plugin_server import OVOSServerTTS, RemoteTTSException

tts = OVOSServerTTS(config={"host": "http://localhost:9666", "tts_timeout": 10})
try:
    tts.get_tts("Hello world", "hello.wav", lang="en-US")
except RemoteTTSException as error:
    print(error)
```

## Load it from mycroft.conf

`ovos-plugin-manager` creates the engine that `tts.module` names, with its section of `mycroft.conf`:

```python
from ovos_plugin_manager.tts import OVOSTTSFactory

tts = OVOSTTSFactory.create()
```

## Class reference

`OVOSServerTTS(config=None)` is a subclass of the `TTS` class of `ovos-plugin-manager`.

`get_tts(sentence, wav_file, lang=None, voice=None)` asks a server for the audio and writes it to `wav_file`. It returns `(wav_file, None)`. The second item is for phonemes, and the plugin gives none. [Requests](requests.md) gives the rules for `lang`, `voice` and errors.

| Property | Value |
| :--- | :--- |
| `host` | The list of configured URLs, or `None`. A single URL becomes a list of one item. |
| `v2` | The `v2` key. |
| `verify_ssl` | The `verify_ssl` key. |
| `tts_timeout` | The `tts_timeout` key. |
| `available_languages` | An empty set. The plugin does not list the languages of the server. |

`OVOSServerTTSValidator` checks neither the language nor the connection. The plugin loads when no server answers, and the failure shows at the first request.

## Entry points

| Group | Name | Object |
| :--- | :--- | :--- |
| `opm.tts` | `ovos-tts-plugin-server` | `ovos_tts_plugin_server:OVOSServerTTS` |
| `opm.tts.config` | `ovos-tts-plugin-server.config` | `ovos_tts_plugin_server:OVOSServerTTSConfig` |

`OVOSServerTTSConfig` is an empty dictionary: the plugin has no preset configurations.

---
[← Prev](requests.md) · [Home](index.md)
