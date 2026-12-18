download ollama
bobo@bobos-MacBook-Air deadline_organizer % python3 llm_client.py
/Users/bobo/Library/Python/3.9/lib/python/site-packages/urllib3/__init__.py:35: NotOpenSSLWarning: urllib3 v2 only supports OpenSSL 1.1.1+, currently the 'ssl' module is compiled with 'LibreSSL 2.8.3'. See: https://github.com/urllib3/urllib3/issues/3020
  warnings.warn(
Hello!

unsuccessful
 a new connection: [Errno 61] Connection refused"))

During handling of the above exception, another exception occurred:

Traceback (most recent call last):
  File "/Users/bobo/Documents/study/deadline_organizer/llm_client.py", line 19, in <module>
    reply = call_model([{"role": "user", "content": "Say hello in one short sentence."}])
  File "/Users/bobo/Documents/study/deadline_organizer/llm_client.py", line 15, in call_model
    raise RuntimeError("Could not reach Ollama: " + str(error))
RuntimeError: Could not reach Ollama: HTTPConnectionPool(host='localhost', port=11434): Max retries exceeded with url: /api/chat (Caused by NewConnectionError("HTTPConnection(host='localhost', port=11434): Failed to establish a new connection: [Errno 61] Connection refused"))