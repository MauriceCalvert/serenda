# Sérenda tools launcher

The launcher is a menu for the tools already in the checkout. Browse to an action to see its inputs and outputs, or give the tool its arguments directly in PowerShell.

Run `.\tools.cmd` from the checkout root to browse tasks. Enter `/` to search by title, description, input, output, or command name. An action shows what it reads and writes before it runs.

PowerShell also supports direct commands.

```powershell
.\tools.cmd --help
.\tools.cmd publish --help
.\tools.cmd search French
.\tools.cmd publish preview
.\tools.cmd publish rebuild --list
.\tools.cmd publish run 'D:\projects\serenda\output\composer\duetto_037'
```

Direct commands pass options and paths through to the underlying tool. Relative paths work from your current directory, just as when you call the tool yourself. Tools that accept options provide their own `--help`. The launcher uses the checkout's Python environment and reports the tool's exit status.

Edit [actions.toml](actions.toml) to change groups, actions, descriptions, or prompts. Each action names a Python script under `tools`. Optional fields provide fixed `args`, `environment` overrides, and `prompts` for interactive input. A prompt supplies a single argument, optionally preceded by its `flag`. Set `required = true` to require a value. Set `accepts_args = false` for scripts that take no arguments. Use `{root}` in fixed arguments when a default path is relative to the checkout.
