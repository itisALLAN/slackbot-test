# File Organizer Script

A Python script designed to help you organize files on your macOS (or any Unix-based system) based on file type and last access date. This tool makes it easy to review what files you can delete from your device.

## Features

- **Scan directories** recursively to find all files
- **Organize by file type** (based on file extension)
- **Organize by last access date** (year and month)
- **Generate detailed JSON reports** for analysis
- **Preview mode** (dry-run) to see changes before they happen
- **Safe defaults** - excludes hidden files and system directories
- **Human-readable statistics** showing file counts and sizes

## Installation

No external dependencies required! The script uses only Python standard library modules.

**Requirements:**
- Python 3.6 or higher
- macOS, Linux, or any Unix-based system

## Usage

### 1. Generate a Report Only

Scan a directory and generate a JSON report without moving any files:

```bash
python file_organizer.py --scan ~/Downloads --report downloads_report.json
```

This will:
- Scan the ~/Downloads directory
- Create a detailed JSON report in `downloads_report.json`
- Print a summary to the console showing file types and access dates

### 2. Preview File Organization (Dry Run)

See what would happen without actually moving files:

```bash
python file_organizer.py --scan ~/Downloads --organize ~/OrganizedFiles --dry-run
```

This will show you where each file would be moved to without making any changes.

### 3. Actually Organize Files

Organize files into a structured directory:

```bash
python file_organizer.py --scan ~/Downloads --organize ~/OrganizedFiles
```

Files will be organized into this structure:
```
~/OrganizedFiles/
├── pdf/
│   ├── 2025-10/
│   │   └── document1.pdf
│   └── 2025-09/
│       └── document2.pdf
├── jpg/
│   └── 2025-10/
│       └── photo.jpg
├── docx/
│   └── 2025-08/
│       └── report.docx
└── ...
```

### 4. Include Hidden Files

By default, hidden files (starting with .) are excluded. To include them:

```bash
python file_organizer.py --scan ~/Documents --report report.json --include-hidden
```

## Command Line Options

| Option | Description |
|--------|-------------|
| `--scan PATH` | **Required.** Directory to scan for files |
| `--organize PATH` | Output directory for organized files (optional) |
| `--report FILE` | Output file for JSON report (default: `file_report.json`) |
| `--dry-run` | Preview changes without actually moving files |
| `--include-hidden` | Include hidden files and directories |
| `--no-summary` | Skip printing summary to console |

## Understanding the Output

### Console Summary

The script prints a summary showing:

1. **Total Statistics**
   - Total number of files found
   - Total size of all files
   - Number of skipped files

2. **Top 10 File Types**
   - Sorted by count
   - Shows file extension, count, and total size

3. **Files by Access Date**
   - Shows last 12 months
   - Most recent first
   - Count and size per month

Example output:
```
======================================================================
FILE ORGANIZATION SUMMARY
======================================================================

Total Files: 1,234
Total Size: 15.32 GB
Skipped Files: 45

----------------------------------------------------------------------
TOP 10 FILE TYPES BY COUNT:
----------------------------------------------------------------------
  .pdf              423 files      3.45 GB
  .jpg              298 files      2.21 GB
  .png              187 files      1.87 GB
  .docx             145 files      892.45 MB
  .txt               89 files      12.34 MB
  ...

----------------------------------------------------------------------
FILES BY ACCESS DATE (MOST RECENT FIRST):
----------------------------------------------------------------------
  2025-10       456 files      4.23 GB
  2025-09       234 files      2.11 GB
  2025-08       189 files      1.87 GB
  ...
```

### JSON Report

The JSON report contains:

- **statistics**: Overall stats about the scan
- **by_file_type**: Breakdown by file extension
- **by_date**: Breakdown by access date (YYYY-MM)
- **organized_view**: Detailed list of all files organized by type and date

This JSON can be used for further analysis, visualization, or scripting.

## Use Cases

### Identify Old, Unused Files

Find files you haven't accessed in over a year:

```bash
python file_organizer.py --scan ~/Documents --report old_files.json
```

Then review the JSON report and look at entries from old dates like "2023-01", "2022-12", etc.

### Clean Up Downloads Folder

See what's taking up space in your Downloads:

```bash
python file_organizer.py --scan ~/Downloads --report downloads.json
```

Check the "by_file_type" section to see which types are using the most space.

### Archive Old Files

Move old files to an archive directory for review:

```bash
python file_organizer.py --scan ~/Documents --organize ~/Archive/Documents-$(date +%Y%m%d)
```

### Free Up Space Before Deletion

1. Generate a report to identify candidates for deletion
2. Use the dry-run to preview organization
3. Organize files into a review folder
4. Review organized files by date
5. Delete entire month folders that you don't need

## Safety Features

- **Dry-run by default** when using --organize without explicit confirmation
- **Excludes system directories** (Applications, Library, System, etc.)
- **Excludes hidden files by default** (can be overridden)
- **Handles duplicate filenames** by appending numbers
- **Error handling** for permission issues and inaccessible files
- **No deletion** - only moves/copies files, never deletes

## Common Workflows

### Workflow 1: Review and Clean Downloads

```bash
# Step 1: Scan and generate report
python file_organizer.py --scan ~/Downloads --report downloads_report.json

# Step 2: Review the report in your favorite JSON viewer or text editor

# Step 3: Preview organization
python file_organizer.py --scan ~/Downloads --organize ~/ReviewForDeletion --dry-run

# Step 4: Actually organize
python file_organizer.py --scan ~/Downloads --organize ~/ReviewForDeletion

# Step 5: Review organized files and delete entire folders you don't need
# For example, delete all PDFs from 2022: rm -rf ~/ReviewForDeletion/pdf/2022-*
```

### Workflow 2: Find Large Old Files

```bash
# Generate report
python file_organizer.py --scan ~/Documents --report docs_report.json

# Use jq or Python to analyze the JSON
# Find files from 2022 or earlier
cat docs_report.json | jq '.organized_view[][] | keys | .[] | select(startswith("2022") or startswith("2021"))'
```

## Tips

1. **Start with a report** - Always generate a report first to understand what you're dealing with
2. **Use dry-run** - Preview changes before committing to them
3. **Backup first** - Consider making a backup before organizing files
4. **Review by date** - Old access dates often indicate files you can delete
5. **Check file types** - Some extensions (like .tmp, .cache) are often safe to delete
6. **Use organized folders** - Organize to a separate folder first, review, then delete

## Troubleshooting

**"Permission denied" errors:**
- Some system files are protected. The script will skip these and continue.
- Run with `--include-hidden` only if needed, as it may encounter more permission issues.

**Script runs slowly:**
- Large directories take time to scan
- Consider scanning subdirectories separately
- Network drives are slower than local drives

**Duplicate files in output:**
- The script automatically handles duplicates by appending numbers
- Example: `file.txt`, `file_1.txt`, `file_2.txt`

## License

This script is provided as-is for personal use. Feel free to modify and distribute.

## Contributing

This script is part of a larger project. Feel free to submit issues or improvements.
