# RRobinHood

A small asynchronous HTTP reverse proxy and round-robin load balancer built with `aiohttp`. It forwards requests to configured upstream servers in order and returns their HTTP responses.

## Local demo

Install the dependencies with Python 3.12:

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Create `rrhood.yml` in the repository root:

```yaml
hosts:
  - http://127.0.0.1:8080
  - http://127.0.0.1:8081
```

Create two upstreams that return different responses:

```sh
demo_dir=$(mktemp -d)
mkdir "$demo_dir/a" "$demo_dir/b"
printf 'upstream A\n' > "$demo_dir/a/index.html"
printf 'upstream B\n' > "$demo_dir/b/index.html"
python -m http.server 8080 --bind 127.0.0.1 --directory "$demo_dir/a" &
server_a=$!
python -m http.server 8081 --bind 127.0.0.1 --directory "$demo_dir/b" &
server_b=$!
python main.py
```

In a second terminal, run:

```sh
for i in 1 2 3 4; do curl -fsS http://127.0.0.1:8000/; done
```

The responses alternate between `upstream A` and `upstream B`. To stop the demo, press Ctrl+C in the first terminal, then run `kill "$server_a" "$server_b"` in that terminal.

## Scope

The proxy listens on localhost by default. Use `--host`, `--port`, or `--config-path` to override the defaults. The default `rr` algorithm rotates across all configured servers. The experimental `rr+` mode also checks upstream health.

Proxy logs report upstream status codes and generic connection failures. Headers, bodies, paths, and query parameters are omitted. Upstream redirects are passed back to clients. This is a local learning project that buffers request and response bodies in memory.
