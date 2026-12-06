# Evidence: blender-glb-export

Recorded by `lp pack check` in the TechRealm sandbox (lp 1.0.7). Re-run it yourself: `logicpacks pack check blender-glb-export`.

## Checks

```yaml
# Run with the pack folder as the working directory.
checks:
  - name: demo-export-in-budget
    description: "Blender builds a demo scene headless, exports GLB, GLB is valid and under budget"
    run: "mkdir -p out && blender -b --python code/export_glb.py -- out/demo.glb --demo --apply-scale && python3 _shared/tools/glbtool.py inspect out/demo.glb --max-tris 100000 --max-bytes 10000000"
    expect_exit: 0
    expect_regex: "EXPORTED[\\s\\S]*GLB OK"
    timeout: 300
```

## Version 1.0.0: 8 of 8 recorded runs passed

| when | route | inputs | env | result | secs |
|---|---|---|---|---|---|
| 2026-12-04T00:33:23 | local-blender | default | darwin-a8f040c2 | PASS | 3.17 |
| 2026-12-04T10:13:00 | local-blender | default | darwin-a8f040c2 | PASS | 2.79 |
| 2026-12-04T17:58:34 | local-blender | default | darwin-a8f040c2 | PASS | 9.66 |
| 2026-12-04T17:58:43 | local-blender | default | darwin-a8f040c2 | PASS | 9.39 |
| 2026-12-04T17:58:46 | local-blender | default | darwin-a8f040c2 | PASS | 2.54 |
| 2026-12-04T18:10:02 | local-blender | default | darwin-a8f040c2 | PASS | 3.75 |
| 2026-12-04T18:10:04 | local-blender | default | darwin-a8f040c2 | PASS | 1.66 |
| 2026-12-04T18:10:07 | local-blender | default | darwin-a8f040c2 | PASS | 2.74 |

