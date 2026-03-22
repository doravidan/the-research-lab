# research-lab/

This directory contains the runtime state and configuration for your research lab.

## Files

- **lab-config.json** — configuration for the lab (name, defaults, behavior flags).
- **queue.example.json** — example queue file. Copy to `queue.json` to get started.
- **queue.json** — (gitignored) your active experiment queue.
- **templates/** — markdown templates for hypothesis documents and council reports.

## Runtime Directories

These are created automatically by the scripts and gitignored:

- **results/** — detailed result artifacts from experiment execution.
- **reports/** — council evaluation reports.
- **archive/** — archived experiments moved out of the active queue.
