# Disk Usage Analyzer

Find out what is eating your disk space. Scans a folder, shows the largest
files, and breaks down usage by file type and extension.

## Features

- Largest files first (configurable limit)
- Total size and file count
- Space grouped by category (images, videos, audio, code, archives, other)
- Top extensions ranked by size
- Handles unreadable files gracefully

## Usage

```bash
# analyze the current directory
python disk_analyzer.py

# analyze another folder, show the 20 biggest files
python disk_analyzer.py ~/Downloads --limit 20
```

## Requirements

Python 3.9+ (standard library only — no pip install needed).