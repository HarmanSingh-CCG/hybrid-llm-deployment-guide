# Security Architecture

## The Problem

Ollama has **zero built-in authentication**. Anyone on your network can hit `http://your-ip:11434` and use your models. This is fine for development, unacceptable for production.

## Three-Layer Defense

```
Layer 1: Network Isolation (Tailscale VPN)
  └── Only devices on your private mesh can reach the machine

Layer 2: Reverse Proxy (Caddy)
  └── API key required for all requests

Layer 3: OS Firewall (macOS pf)
  └── Port 11434 blocked from LAN, only localhost + VPN allowed
```

## Layer 1: Caddy Reverse Proxy

```bash
brew install caddy
```

Create a Caddyfile:

```caddyfile
{
    auto_https off
}

:8443 {
    bind 0.0.0.0

    # Audit logging (JSON format)
    log {
        output file /path/to/logs/access.log
        format json
    }

    # API key authentication
    @no_api_key {
        not header X-API-Key YOUR_API_KEY_HERE
    }
    respond @no_api_key "Unauthorized" 401

    # Route fine-tuned models to MLX server
    handle_path /mlx/* {
        reverse_proxy localhost:11435 {
            transport http {
                read_timeout 120s
                write_timeout 120s
            }
        }
    }

    # Everything else goes to Ollama
    reverse_proxy localhost:11434 {
        transport http {
            read_timeout 120s
            write_timeout 120s
        }
    }
}
```

Generate an API key:

```bash
openssl rand -hex 32
```

> **Gotcha: `bind 0.0.0.0` is required.** Without it, macOS Caddy only binds IPv6. Tailscale uses IPv4 addresses (100.x.x.x), so connections silently fail with a timeout. This one line cost hours of debugging.

## Layer 2: macOS Firewall (pf)

Create `/etc/pf.anchors/com.your-org.ollama`:

```
# Allow localhost (Caddy on same machine)
pass in quick on lo0 proto tcp from any to any port 11434

# Allow Tailscale subnet (100.64.0.0/10 is Tailscale's CGNAT range)
pass in quick proto tcp from 100.64.0.0/10 to any port 11434

# Block everything else
block in quick proto tcp from any to any port 11434
```

Add to `/etc/pf.conf`:

```
anchor "com.your-org.ollama"
load anchor "com.your-org.ollama" from "/etc/pf.anchors/com.your-org.ollama"
```

Activate:

```bash
sudo pfctl -f /etc/pf.conf
sudo pfctl -e
sudo pfctl -sr | grep 11434   # verify rules loaded
```

## Layer 3: Tailscale VPN

```bash
# Mac App Store install (recommended — handles system tunnel automatically)
# Or: brew install tailscale

tailscale up
tailscale status   # shows your Tailscale IP (100.x.x.x)
```

**Result:** Ollama is only accessible via `YOUR_TAILSCALE_IP:8443` with a valid API key. No internet exposure, no LAN snooping.

---
[<- Previous: Intelligent Routing](05-intelligent-routing.md) | [Home](../README.md) | [Next: Remote Access with Tailscale ->](07-remote-access.md)
