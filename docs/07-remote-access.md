# Remote Access with Tailscale

## Server Setup (Always-On Machine)

```bash
# Install Tailscale (Mac App Store version recommended)
tailscale up
tailscale ip    # Note your IP, e.g., YOUR_TAILSCALE_IP
```

## Client Setup (Laptop/Remote Machine)

**Mac App Store version:**
```bash
# Just open the app and authenticate — handles everything
```

**Homebrew CLI version:**
```bash
# IMPORTANT: Do NOT use --tun=userspace-networking
sudo tailscaled &
sleep 3
tailscale up
```

> **Critical gotcha:** If you start `tailscaled` with `--tun=userspace-networking`, only the `tailscale` CLI can use the tunnel. Regular apps (curl, browsers) can't route traffic through it. `tailscale ping` will work but `curl` will timeout. The fix: run `sudo tailscaled` without the flag.

## Test from Remote Device

```bash
# Should return 401 (proves connectivity)
curl http://YOUR_TAILSCALE_IP:8443/api/tags

# Should return model list (proves auth)
curl -H "X-API-Key: YOUR_KEY" http://YOUR_TAILSCALE_IP:8443/api/tags

# Chat remotely
curl -H "X-API-Key: YOUR_KEY" http://YOUR_TAILSCALE_IP:8443/api/chat \
  -d '{"model":"my-model","messages":[{"role":"user","content":"Hello"}],"stream":false}'
```

---
[<- Previous: Security Architecture](06-security-architecture.md) | [Home](../README.md) | [Next: Fine-Tuning with LoRA on Apple Silicon ->](08-fine-tuning-lora.md)
