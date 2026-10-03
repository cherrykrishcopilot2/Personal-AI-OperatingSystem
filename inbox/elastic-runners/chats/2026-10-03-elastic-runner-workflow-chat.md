# Elastic Runner Platform: Developer Workflow Flow

**Captured from ChatGPT conversation**

## Cherry

> go through the sources and let me know your understanding

## ChatGPT

The project is centered on replacing static self-hosted CI/CD runners with an elastic Kubernetes-based runner platform using GitHub Actions Runner Controller (ARC).

The core runtime idea is:

```text
GitHub Actions job demand
        ↓
ARC detects demand
        ↓
ARC creates ephemeral runner pods
        ↓
Kubernetes schedules pods
        ↓
Cluster autoscaling adds nodes when required
        ↓
Job executes
        ↓
Artifacts/logs are persisted
        ↓
Runner pod is destroyed
        ↓
Unused node capacity scales back down
```

The main architectural distinction is:

```text
GitHub = creates JOB demand
ARC = creates RUNNER demand
Kubernetes Autoscaler = creates NODE capacity
```

The platform also separates normal ephemeral runners from specialized or licensed workloads that may require longer-lived infrastructure.

---

## Cherry

> So give me the flow when a developer runs the workflow

## ChatGPT

When a developer triggers a GitHub Actions workflow, the flow is:

```text
Developer
   │
   ▼
GitHub Actions Workflow
   │
   ▼
Job enters GitHub queue
   │
   ▼
ARC Listener detects matching job demand
   │
   ▼
ARC increases desired runner count
   │
   ▼
Kubernetes creates an ephemeral Runner Pod
   │
   ├── Enough node capacity?
   │        ├── Yes → schedule pod
   │        └── No → Cluster Autoscaler / Karpenter adds node
   │
   ▼
Runner Pod starts
   │
   ▼
Readiness checks complete
   │
   ▼
Runner registers and becomes available
   │
   ▼
GitHub assigns the queued job
   │
   ▼
Job executes
   │
   ▼
Logs / artifacts are persisted
   │
   ▼
Job completes
   │
   ▼
Runner Pod is destroyed
   │
   ▼
Unused nodes eventually scale down
```

### Step 1: Developer triggers the workflow

A developer pushes code, opens/merges a pull request, or manually runs a workflow.

Example:

```yaml
jobs:
  build:
    runs-on: runner-medium
```

The `runs-on` label determines which runner pool should execute the job.

### Step 2: GitHub queues the job

GitHub creates the workflow job and waits for a compatible runner.

```text
Job needs: runner-medium
```

If no matching runner is available, the job remains queued.

### Step 3: ARC Listener detects demand

The ARC listener watches for matching GitHub Actions jobs.

```text
GitHub:
"A Medium job is waiting"

ARC Listener:
"A Medium runner is needed"
```

### Step 4: ARC increases runner capacity

ARC updates the desired ephemeral runner count.

```text
Current runners: 0
Queued jobs: 1
Desired runners: 1
```

### Step 5: Kubernetes creates the runner pod

Conceptually:

```text
ARC
 ↓
EphemeralRunnerSet
 ↓
EphemeralRunner
 ↓
Runner Pod
```

### Step 6: Kubernetes schedules the pod

If there is enough node capacity, the pod is scheduled immediately.

If not:

```text
Pending Runner Pod
       ↓
Cluster Autoscaler / Karpenter
       ↓
New worker node
       ↓
Runner Pod scheduled
```

Memorable analogy:

```text
ARC = I need more workers
Kubernetes Autoscaler = I need more desks/buildings for those workers
```

### Step 7: Runner starts and becomes ready

The runner container starts from its configured image and completes any readiness or dependency checks.

```text
Pod Running ≠ Runner Ready
```

A runner should only accept jobs after required dependencies are reachable.

### Step 8: GitHub assigns the job

Once the runner is ready, GitHub assigns the queued workflow job to it.

### Step 9: The job executes

Typical steps may include:

```text
Checkout
  ↓
Restore dependencies
  ↓
Build
  ↓
Test
  ↓
Security scan
  ↓
Package / publish
```

### Step 10: Persist important outputs

Because the runner is ephemeral, anything that must survive the job has to be stored elsewhere.

Examples:

- build artifacts
- logs
- test reports
- scan results
- debug data

### Step 11: Job finishes and runner disappears

The runner is intended for one job only.

```text
Job completes
    ↓
Runner deregisters
    ↓
Runner Pod deleted
```

### Step 12: Nodes can scale down

If extra nodes were created for demand and are no longer needed:

```text
Runner pods gone
      ↓
Nodes underutilized
      ↓
Cluster Autoscaler / Karpenter
      ↓
Scale down / consolidate
```

## Concrete example

```text
Developer pushes commit
        ↓
GitHub workflow starts
        ↓
Job requests runner-medium
        ↓
No runner is currently available
        ↓
GitHub queues job
        ↓
ARC listener detects demand
        ↓
ARC requests one runner
        ↓
Kubernetes creates Runner Pod
        ↓
No node capacity exists
        ↓
Autoscaler adds node
        ↓
Runner Pod starts
        ↓
Runner becomes ready
        ↓
GitHub assigns job
        ↓
Build + test + scan
        ↓
Artifacts uploaded
        ↓
Job completes
        ↓
Runner Pod deleted
        ↓
Node later scales down
```

## Revision definitions

**ARC:** A Kubernetes operator that creates and manages autoscaling GitHub Actions self-hosted runners.

**Runner Scale Set:** A logical pool of GitHub Actions runners managed by ARC and scaled according to job demand.

**Ephemeral Runner:** A runner created for a job and removed after that job completes.

**Cluster Autoscaler:** A component that adds or removes Kubernetes worker nodes according to pod scheduling demand.

**Listener:** The ARC component that watches GitHub Actions job demand for a runner scale set.

## One-line memory model

> **GitHub creates the job, ARC creates the runner, Kubernetes provides the compute, the job executes, and the runner disappears.**
