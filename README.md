# K3s Speed Test

Periodic internet speed test running on your K3s cluster with a web dashboard.

## What it does

- Runs a speed test **once daily at 6:00 AM UTC** (+ random jitter) via a Kubernetes CronJob
- Stores results in a Longhorn persistent volume as JSONL
- Serves a web dashboard with a combined chart showing download, upload, and latency over time
- Builds a **multi-arch image** (arm64 + amd64) and prefers scheduling on arm64 nodes

## Quick Start

```bash
# Build and deploy everything
chmod +x deploy.sh
./deploy.sh

# Check the dashboard LoadBalancer IP
kubectl -n speed-test get svc speedtest-dashboard
```

The dashboard is exposed as a `LoadBalancer` on port 80.

## Deploying to a remote K3s cluster

Create a `.env` file (see `.env.example`):

```
SERVER=10.0.0.30
SSH_USER=ubuntu
```

Then run `./deploy.sh`. The image is built locally, transferred via `scp`, and imported into the remote k3s containerd. Helm runs locally against your configured kubecontext.

## Manual test run

```bash
kubectl -n speed-test create job --from=cronjob/speedtest speedtest-manual
kubectl -n speed-test logs job/speedtest-manual
```

## Components

- **CronJob** - Runs the Ookla `speedtest` binary daily, appends JSON results to `results.jsonl`
- **PVC** - Persistent storage using `longhorn` storage class
- **Dashboard** - Python HTTP server with Chart.js visualization, single replica

## Configuration

Edit `chart/values.yaml` to customize:

| Key | Default | Description |
|-----|---------|-------------|
| `schedule` | `"0 6 * * *"` | Cron schedule for speed tests |
| `jitterMinutes` | `30` | Random delay (0-N minutes) to stagger test runs |
| `storage.size` | `100Mi` | PVC size |
| `storage.storageClass` | `longhorn` | Storage class |
| `dashboard.image` | `speedtest-dashboard` | Dashboard image name |
| `dashboard.tag` | `latest` | Dashboard image tag |
| `dashboard.pullPolicy` | `Never` | Image pull policy |
| `dashboard.replicas` | `1` | Number of dashboard replicas |
| `dashboard.containerPort` | `8080` | Container port |
| `service.type` | `LoadBalancer` | Kubernetes service type |
| `service.port` | `80` | Service port |
| `ingress.enabled` | `false` | Enable ingress |

Or override at install time:

```bash
helm install speed-test chart/ -n speed-test --create-namespace \
  --set schedule="0 */2 * * *" \
  --set storage.size=500Mi \
  --set dashboard.replicas=2
```
