# OVOS TTS Server Plugin

<!-- agent-hint
covers: what the plugin does, install, configuration keys, one Python example and the documentation pages
source: ovos_tts_plugin_server/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) text-to-speech plugin sends text to an [OpenVoiceOS TTS Server](https://github.com/OpenVoiceOS/ovos-tts-server) over HTTP. It saves the audio that the server returns. The default configuration of OpenVoiceOS selects this plugin.

## Install

```bash
uv pip install --prerelease=allow ovos-tts-plugin-server
```

Run the command in the environment that runs OpenVoiceOS, then restart OpenVoiceOS. Use `--prerelease=allow`, because the stable release 0.0.5 has a different list of public servers, has no fallback to the legacy endpoint and needs `ovos-plugin-manager` below version 3.

The device must reach a TTS server: your own server or a public one.

## Configuration

Put the keys in `mycroft.conf`:

```json
{
  "tts": {
    "module": "ovos-tts-plugin-server",
    "ovos-tts-plugin-server": {
      "host": "http://localhost:9666",
      "v2": true,
      "verify_ssl": true,
      "tts_timeout": 5
    }
  }
}
```

| Key | Default | Effect |
| :--- | :--- | :--- |
| `host` | not set | The URL of one server, or a list of URLs. |
| `v2` | `true` | The plugin asks `/v2/synthesize` first. With `false`, it asks only `/synthesize/<text>`. |
| `verify_ssl` | `true` | The plugin checks the TLS certificate of the server. |
| `tts_timeout` | `5` | The timeout in seconds of each HTTP request. |
| `voice` | `default` | The voice name for the server. With `default`, the plugin sends no voice. |
| `lang` | the global `lang` | The language when a call gives none. |

When `host` is not set, the plugin sends each sentence to a public server. When that server fails, the plugin sends the sentence to the other public server too. To keep your text on your own hardware, [run your own server](docs/servers.md).

## Example

This program needs a server on `localhost` port 9666:

```python
from ovos_tts_plugin_server import OVOSServerTTS

tts = OVOSServerTTS(config={"host": "http://localhost:9666"})
tts.get_tts("Hello world", "hello.wav", lang="en-US")
```

`get_tts` writes the audio to `hello.wav` and returns `("hello.wav", None)`.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Servers](docs/servers.md) | Run your own server, use several servers, and know the public servers. |
| [Requests](docs/requests.md) | What the plugin sends, the order of the servers, fallback, errors and cache. |
| [Use from Python](docs/python.md) | The class, its signatures and its entry points. |
| [TTS Server Deployment](https://openvoiceos.github.io/beta-technical-manual/tts-server-deployment/) | The page of the OVOS technical manual about a TTS server and this plugin. |

## License

Apache-2.0. See [LICENSE](LICENSE).
