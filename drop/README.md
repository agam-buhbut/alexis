# Drop folder

Put source media here, one directory per series:

```
drop/The Wire/S01E02 - The Detail.mp4
```

Then trigger ingest:

```
curl -X POST http://localhost:8080/admin/ingest/scan
```

Files that do not match the convention are reported as rejections rather than
failing the batch. Rescanning is idempotent.
