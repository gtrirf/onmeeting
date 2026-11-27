# OnMeeting C4 Model (Structurizr)

[`workspace.dsl`](workspace.dsl) is the source model for the C4 views. It is deliberately simple, and its layout flows top to bottom. The explanations and GitHub-readable Mermaid versions are in:

- [01 — System Context](../01-c4-system-context.md) (view key `SystemContext`)
- [02 — Containers](../02-c4-container.md) (view key `Containers`)
- [03 — Components](../03-c4-components.md) (view keys `ApiComponents`, `RealtimeComponents`, `MediaWorkerComponents`, `AiWorkerComponents`, `IntegrationWorkerComponents`)

The code level ([04 — Code](../04-c4-code.md)) is written as Mermaid class diagrams only, because Structurizr DSL has no code-level view.

## Viewing

Run the Structurizr `local` command with this directory mounted, then open `http://localhost:8080`:

```bash
docker run -it --rm -p 8080:8080 -v PATH:/usr/local/structurizr structurizr/structurizr local
```

Replace `PATH` with the absolute path of this directory. Alternatively, paste the DSL into the [Structurizr playground](https://playground.structurizr.com).

Structurizr creates `workspace.json` and a `.structurizr/` folder here when it runs. These are generated files. Edit `workspace.dsl` instead. When the DSL changes, delete `workspace.json` if Structurizr keeps showing an old layout.
