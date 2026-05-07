# GitFS — Git-backed Personal Cold Storage

## Concept

Use GitHub repositories as dumb chunk storage. A local SQLite index tracks where every piece of every file lives. Files are split into chunks, pushed into repos, and reassembled on demand.

## Index (SQLite)

```
files   → id, name, size, chunk_count, created_at
chunks  → id, file_id, chunk_index, repo, path_in_repo, size
repos   → id, name, used_bytes, github_clone_url
```

## Write Flow

1. Split file into N chunks (e.g. 50MB each)
2. If current repo has less than 800MB free, use it — else create new repo via GitHub API
3. Push chunk as a plain file (`chunks/abc123`)
4. Insert chunk location into SQLite

## Read Flow

1. Query SQLite for all chunks of requested file, ordered by index
2. For each unique repo: `git clone --depth 1 --filter=blob:none --sparse <url>`, checkout only needed paths
3. Concatenate chunks in order
4. Delete local clone

## Repo Naming

`gitfs-store-001`, `gitfs-store-002`, ... auto-incremented when a repo fills up.

## Limits

- GitHub soft limit: 1GB/repo, 100MB/file — chunk size must stay under 100MB
- API rate limit: 5000 req/hour — fine for personal use
- Clone speed: bottleneck is GitHub bandwidth, not yours
- Not for frequent access — treat it as cold/archive storage only

## CLI Interface

```
gitfs push <file>      # chunk, push, index
gitfs pull <file>      # reassemble from repos
gitfs list             # show indexed files
gitfs status           # repo usage summary
```

## Stack

- Python
- `gitpython` or raw subprocess git calls
- SQLite via `sqlite3`
- GitHub API via `httpx` + personal access token
