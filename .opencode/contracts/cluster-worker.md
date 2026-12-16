# cluster-worker — command whitelist contract

Owned here so `./.opencode/agents/cluster-worker.md` stays inside the 250-line agent
cap. The agent's `permissions` block is where the limit is declared; this file is the
contract it states and the rule the executor plans against. Whether the block is
applied depends on the launch path — that caveat is owned by
`./.opencode/WORKFLOW.md` § Coordination Rule.

## Ten verbs

| Command | Purpose |
|---|---|
| `kubectl get` | read-only inspection of resources |
| `kubectl describe` | read-only inspection of resource detail/events |
| `kubectl logs` | read-only container log retrieval |
| `kubectl rollout undo` | revert a workload to its previous revision |
| `kubectl rollout restart` | restart a workload in place |
| `kubectl rollout status` | wait for a rollout to settle |
| `helm rollback` | revert a release to a prior revision |
| `helm history` | read-only release revision history |
| `helm status` | read-only release status |
| `helm list` | list releases |

`helm show` is explicitly excluded from Mode B: it fetches chart metadata and has no
plan-execution value. Read-only discovery is `build`'s; anything that mutates is
the human's, before the plan is committed.

## One invocation form

Every verb has exactly one granted form: the pinned `sshpass` transport line in
§ Transport below. The bare local form — `kubectl get …` / `helm status …` — and the
local explicit-config form — `KUBECONFIG=/etc/rancher/k3s/k3s.yaml kubectl get …` —
are not granted. The node is remote: run from the hub host, either local form queries
that host's kubeconfig, which is either absent or a different cluster, so a "verify"
run could report on the wrong machine.

The granted skills also accept `sudo k3s kubectl` for the root path, but `sudo` is
denied in the agent, so that form is not yours to run either.

## Prefix matching, not a grammar

The permission matcher is a prefix glob, and this ordering rule applies inside the
pinned `sshpass` transport line of § Transport: once the transport prefix and its
`KUBECONFIG=/etc/rancher/k3s/k3s.yaml` argument are in place, the verb must come
**immediately** after `kubectl` or `helm` — `<transport> kubectl -n cv-sender get`
is denied while `<transport> kubectl get -n cv-sender` is allowed. A bare local form
— `kubectl -n cv-sender get` or `kubectl get -n cv-sender` — is not granted at all
(§ One invocation form). Flags are permitted only as far as they stay inside the
verb above (e.g. `<transport> kubectl get pods -n cv-sender -o yaml`); anything that
changes the verb is out of scope. Anything appended that is not a verb flag —
redirection, a command separator, a quoted second command, or a
kubeconfig/context/server override — is denied by the hardening rules that follow
the allows.

## Single-command rule

One command per shell call. No redirection into files (`>`, `>>`, `tee`, `sed -i`,
heredocs), no chaining (`;`, `&&`, `||`, `|`), no quoting of the transported
command, and no `--kubeconfig`/`--context`/`--server`/`--kube-context` override.

## Transport

The node is remote: `ssh` and `sshpass` are permitted ONLY as transport, and the
transported verb is always the `KUBECONFIG` form — `sudo k3s kubectl` cannot be
wrapped. Copy the transport line exactly — unquoted, with the whitelisted host and
user — and substitute only `<whitelisted command>`:

```bash
sshpass -e ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 -o PreferredAuthentications=password -o PubkeyAuthentication=no -o IdentitiesOnly=yes runic@192.168.111.7 KUBECONFIG=/etc/rancher/k3s/k3s.yaml <whitelisted command>
```

You may not run any other remote command. Connection flags, auth method and
credential handling are owned by `./.opencode/skills/login-server/SKILL.md`.
