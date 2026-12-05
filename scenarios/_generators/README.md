# Book generators

Each script rebuilds one book and its paired variant (`scenario.json` and
`reference_trace.json`) under `scenarios/`. Edit the script, not the JSON, when
changing a book, then run it and the tests:

```sh
python3 scenarios/_generators/<book>.py
python3 -m unittest discover -s tests
```

These scripts hold the answers. They must never be packaged into a task.
