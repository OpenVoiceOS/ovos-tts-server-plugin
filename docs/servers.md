# Servers

<!-- agent-hint
covers: how to run a TTS server for the plugin, the host key, the public servers and TLS
source: ovos_tts_plugin_server/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: requests.md, ../README.md
-->

This page shows how to run your own server for the plugin. It also lists the public servers that the plugin uses when `host` is not set.

## Run your own server

With your own server, your text stays on your hardware. You do not depend on the uptime of another party, and you select the voices.

1. Install the server and a TTS engine:

   ```bash
   uv pip install --prerelease=allow ovos-tts-server phoonnx
   ```

   The command accepts prereleases, as the documentation of the two packages asks.

2. Start the server:

   ```bash
   ovos-tts-server --engine ovos-tts-plugin-phoonnx
   ```

   By default, the server listens on port 9666 on all network interfaces.

3. Set `host` in `mycroft.conf` on the OpenVoiceOS device. Use `http://localhost:9666` when the server runs on the same machine. Otherwise, use the address of the server machine:

   ```json
   {
     "tts": {
       "module": "ovos-tts-plugin-server",
       "ovos-tts-plugin-server": {
         "host": "http://192.168.1.50:9666"
       }
     }
   }
   ```

4. Restart OpenVoiceOS.

[phoonnx](https://github.com/TigreGotico/phoonnx) runs ONNX voices. It downloads a voice at the first use. When a request names no voice, it selects one for the language. The server passes the `lang` and `voice` of each request to the engine. To run it in a container, read the [phoonnx Docker page](https://github.com/TigreGotico/phoonnx/blob/dev/docs/docker.md).

The `--engine` option of [ovos-tts-server](https://github.com/OpenVoiceOS/ovos-tts-server) takes the name of an OVOS TTS plugin, so you can serve another engine.

## Use several servers

`host` also takes a list:

```json
{
  "tts": {
    "module": "ovos-tts-plugin-server",
    "ovos-tts-plugin-server": {
      "host": ["http://192.168.1.50:9666", "http://192.168.1.51:9666"]
    }
  }
}
```

The plugin tries the servers in the order of the list. When `host` is set, the plugin does not use a public server.

Write each URL without a final slash. The plugin adds the endpoint path to the value as it is. The URL can contain a path prefix, for example `https://example.org/tts`.

## Public servers

When `host` is not set, the plugin uses these servers. It puts them in a random order for each request.

- `https://tts.openvoiceos.pt`
- `https://tts.smartgic.io/piper`

> **The public servers are a community courtesy for demos.** They give no guarantee of uptime,
> latency, voices or privacy. They can change or stop without notice.

The server that answers receives each sentence that the plugin sends to it. Do not use the public servers in production, or for text that a third party must not receive.

## TLS certificates

The plugin checks the TLS certificate of the server. To turn off the check, set `verify_ssl` to `false`. The plugin then writes a warning to the log. Use this value only for tests. For normal use, get a certificate from a private certificate authority or from [Let's Encrypt](https://letsencrypt.org/).

---
[Home](index.md) · [Next →](requests.md)
