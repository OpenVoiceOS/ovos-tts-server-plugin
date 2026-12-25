# Requests

<!-- agent-hint
covers: server order, HTTP endpoints, query parameters, fallback, errors and the audio cache
source: ovos_tts_plugin_server/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: servers.md, python.md
-->

This page says what the plugin sends to a server, and what it does when a server fails.

## Order of the requests

```mermaid
flowchart TD
    A[get_tts] --> B{Is host set?}
    B -- yes --> C[Servers of host, in list order]
    B -- no --> D[Public servers, in random order]
    C --> E[Take the next server]
    D --> E
    E --> F{Is v2 true?}
    F -- yes --> G["GET /v2/synthesize"]
    F -- no --> H["GET /synthesize/TEXT"]
    G -- failure --> H
    G -- success --> W[Write the audio file]
    H -- success --> W
    H -- "failure, servers left" --> E
    H -- "failure, no server left" --> X[RemoteTTSException]
```

## Endpoints

| Request | When the plugin sends it |
| :--- | :--- |
| `GET <host>/v2/synthesize` | First, when `v2` is `true`. |
| `GET <host>/synthesize/<text>` | After a failed v2 request. When `v2` is `false`, it is the only request to each server. |

The query parameters are:

| Parameter | When the plugin sends it |
| :--- | :--- |
| `lang` | In each request. |
| `voice` | When the `voice` argument of `get_tts` has a value other than `default`. |
| `utterance` | In the v2 request only. It holds the text. |

In the legacy request, the plugin puts the text in the URL path and does not escape the characters `/`, `?` and `#`. With a `/` in the text, `ovos-tts-server` finds no matching endpoint and the request fails. With a `?` or a `#`, the server speaks only the text before that character. [Issue 62](https://github.com/OpenVoiceOS/ovos-tts-server-plugin/issues/62) tracks this limit.

## Language and voice

When OpenVoiceOS speaks a reply, `ovos-plugin-manager` calls `get_tts` with the language of the session and with the configured voice. The session language has priority over the `lang` key of the plugin.

In a direct `get_tts` call, the plugin takes the `lang` argument. Without it, the plugin takes the `lang` key, and without that key it takes the language of the session. A direct call sends a voice only when you give the `voice` argument. The `voice` key has no effect on a direct call.

The plugin does not check the language or the voice. The server decides what it can speak.

## Failures

A request fails in two cases:

- The HTTP library raises an error, for example when it cannot connect, or when the server is silent for longer than `tts_timeout` seconds.
- The server answers with an HTTP status of 400 or higher.

The plugin writes each failure to the log. When all requests fail, it raises `RemoteTTSException` with the message `All OVOS TTS servers are down!`. With `v2` set to `true`, each server gets up to two requests. A server that does not answer can then cost two timeouts.

`ovos-audio` then speaks with the engine that `tts.fallback_module` names, when you set one.

## The audio file

The plugin writes the body of a successful answer to the `.wav` file as it is. It does not convert the audio, and it does not check the content.

## Cache

`ovos-plugin-manager` keeps the audio of each sentence in a cache. While the cache holds a sentence, OpenVoiceOS speaks it again with the same voice and language without a call to the server. The cache does not depend on `host`. To turn off the cache, set `enable_cache` to `false` in the plugin section of `mycroft.conf`. A direct `get_tts` call does not use the cache.

---
[← Prev](servers.md) · [Home](index.md) · [Next →](python.md)
