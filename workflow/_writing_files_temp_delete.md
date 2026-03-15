## Writing Files

Two tools write to the user's Windows filesystem. Both use identical parameters
(`content`, `path`).

`git-bash:write_file` — always available, no tool_search required. Use this
by default.

`Filesystem:write_file` — deferred. Requires tool_search to load, and the
query must be specific enough to surface it: "write file" alone may not rank
it high enough in the 5-result limit. Use "write_file create directory move"
or similar. Once loaded it works identically to git-bash:write_file.

There is no measurable speed difference for files of typical size.