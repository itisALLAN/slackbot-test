#!/usr/bin/env python3
"""
File Organizer Script for macOS

This script helps organize files based on:
1. File type (extension)
2. Year and month of last access

Purpose: Make it easy to review and identify files that can be deleted.

Usage:
    python file_organizer.py --scan /path/to/directory --output report.json
    python file_organizer.py --scan /path/to/directory --organize /path/to/output --dry-run
    python file_organizer.py --scan /path/to/directory --organize /path/to/output
"""

import os
import sys
import json
import argparse
import shutil
from datetime import datetime
from pathlib import Path
from collections import defaultdict
import time


class FileOrganizer:
    def __init__(self, scan_path, output_path=None, dry_run=True, exclude_hidden=True):
        """
        Initialize the File Organizer

        Args:
            scan_path: Directory to scan for files
            output_path: Directory where organized files will be placed (optional)
            dry_run: If True, only generate report without moving files
            exclude_hidden: If True, skip hidden files and directories
        """
        self.scan_path = Path(scan_path).expanduser().resolve()
        self.output_path = Path(output_path).expanduser().resolve() if output_path else None
        self.dry_run = dry_run
        self.exclude_hidden = exclude_hidden
        self.file_data = defaultdict(lambda: defaultdict(list))
        self.stats = {
            'total_files': 0,
            'total_size': 0,
            'skipped_files': 0,
            'by_type': defaultdict(lambda: {'count': 0, 'size': 0}),
            'by_year_month': defaultdict(lambda: {'count': 0, 'size': 0})
        }

    def get_file_type(self, file_path):
        """Get file type based on extension"""
        ext = file_path.suffix.lower()
        if not ext:
            return 'no_extension'
        return ext[1:]  # Remove the dot

    def get_access_date_key(self, file_path):
        """Get year-month string from file's last access time"""
        try:
            access_time = os.path.getatime(file_path)
            date = datetime.fromtimestamp(access_time)
            return date.strftime('%Y-%m'), date
        except (OSError, ValueError) as e:
            print(f"Warning: Could not get access time for {file_path}: {e}")
            return 'unknown', None

    def should_skip(self, path):
        """Determine if a file/directory should be skipped"""
        if self.exclude_hidden and path.name.startswith('.'):
            return True

        # Skip system directories on macOS
        skip_dirs = {'.Trash', 'Library', 'System', 'Applications',
                     '.DS_Store', '.localized'}
        if path.name in skip_dirs:
            return True

        return False

    def scan_directory(self):
        """Scan directory and collect file information"""
        print(f"Scanning directory: {self.scan_path}")

        if not self.scan_path.exists():
            raise ValueError(f"Directory does not exist: {self.scan_path}")

        if not self.scan_path.is_dir():
            raise ValueError(f"Path is not a directory: {self.scan_path}")

        for root, dirs, files in os.walk(self.scan_path):
            root_path = Path(root)

            # Filter out directories to skip
            if self.exclude_hidden:
                dirs[:] = [d for d in dirs if not self.should_skip(root_path / d)]

            for filename in files:
                file_path = root_path / filename

                if self.should_skip(file_path):
                    self.stats['skipped_files'] += 1
                    continue

                try:
                    # Get file info
                    file_size = file_path.stat().st_size
                    file_type = self.get_file_type(file_path)
                    date_key, date_obj = self.get_access_date_key(file_path)

                    # Store file information
                    file_info = {
                        'path': str(file_path),
                        'name': filename,
                        'size': file_size,
                        'size_human': self.format_size(file_size),
                        'type': file_type,
                        'access_date': date_key,
                        'access_date_full': date_obj.isoformat() if date_obj else 'unknown'
                    }

                    # Organize by type and date
                    self.file_data[file_type][date_key].append(file_info)

                    # Update statistics
                    self.stats['total_files'] += 1
                    self.stats['total_size'] += file_size
                    self.stats['by_type'][file_type]['count'] += 1
                    self.stats['by_type'][file_type]['size'] += file_size
                    self.stats['by_year_month'][date_key]['count'] += 1
                    self.stats['by_year_month'][date_key]['size'] += file_size

                except (OSError, PermissionError) as e:
                    print(f"Warning: Could not access {file_path}: {e}")
                    self.stats['skipped_files'] += 1
                    continue

        print(f"Scan complete. Found {self.stats['total_files']} files "
              f"({self.format_size(self.stats['total_size'])})")

    @staticmethod
    def format_size(size_bytes):
        """Convert bytes to human-readable format"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} PB"

    def generate_report(self, output_file='file_report.json'):
        """Generate a JSON report of organized files"""
        report = {
            'scan_date': datetime.now().isoformat(),
            'scan_path': str(self.scan_path),
            'statistics': {
                'total_files': self.stats['total_files'],
                'total_size': self.stats['total_size'],
                'total_size_human': self.format_size(self.stats['total_size']),
                'skipped_files': self.stats['skipped_files'],
                'file_types_count': len(self.stats['by_type']),
                'date_ranges': sorted(self.stats['by_year_month'].keys())
            },
            'by_file_type': {},
            'by_date': {},
            'organized_view': {}
        }

        # Organize by file type
        for file_type, type_stats in sorted(self.stats['by_type'].items()):
            report['by_file_type'][file_type] = {
                'count': type_stats['count'],
                'total_size': type_stats['size'],
                'total_size_human': self.format_size(type_stats['size'])
            }

        # Organize by date
        for date_key, date_stats in sorted(self.stats['by_year_month'].items(), reverse=True):
            report['by_date'][date_key] = {
                'count': date_stats['count'],
                'total_size': date_stats['size'],
                'total_size_human': self.format_size(date_stats['size'])
            }

        # Detailed organized view
        for file_type, dates in sorted(self.file_data.items()):
            report['organized_view'][file_type] = {}
            for date_key, files in sorted(dates.items(), reverse=True):
                report['organized_view'][file_type][date_key] = files

        # Save report
        with open(output_file, 'w') as f:
            json.dump(report, f, indent=2)

        print(f"\nReport saved to: {output_file}")
        return report

    def print_summary(self):
        """Print a summary of the scan to console"""
        print("\n" + "="*70)
        print("FILE ORGANIZATION SUMMARY")
        print("="*70)

        print(f"\nTotal Files: {self.stats['total_files']}")
        print(f"Total Size: {self.format_size(self.stats['total_size'])}")
        print(f"Skipped Files: {self.stats['skipped_files']}")

        print("\n" + "-"*70)
        print("TOP 10 FILE TYPES BY COUNT:")
        print("-"*70)
        sorted_types = sorted(self.stats['by_type'].items(),
                            key=lambda x: x[1]['count'], reverse=True)
        for file_type, stats in sorted_types[:10]:
            print(f"  .{file_type:15s} {stats['count']:6d} files  "
                  f"{self.format_size(stats['size']):>12s}")

        print("\n" + "-"*70)
        print("FILES BY ACCESS DATE (MOST RECENT FIRST):")
        print("-"*70)
        sorted_dates = sorted(self.stats['by_year_month'].items(), reverse=True)
        for date_key, stats in sorted_dates[:12]:  # Show last 12 months
            print(f"  {date_key:10s} {stats['count']:6d} files  "
                  f"{self.format_size(stats['size']):>12s}")

        print("\n" + "="*70)

    def organize_files(self):
        """
        Organize files into directory structure:
        output_path/file_type/YYYY-MM/filename
        """
        if not self.output_path:
            raise ValueError("Output path must be specified to organize files")

        if self.dry_run:
            print("\n[DRY RUN MODE] - No files will be moved")

        print(f"\nOrganizing files to: {self.output_path}")

        moved_count = 0
        error_count = 0

        for file_type, dates in self.file_data.items():
            for date_key, files in dates.items():
                # Create target directory: output_path/file_type/YYYY-MM
                target_dir = self.output_path / file_type / date_key

                for file_info in files:
                    source_path = Path(file_info['path'])
                    target_path = target_dir / file_info['name']

                    # Handle duplicate filenames
                    if target_path.exists():
                        base_name = target_path.stem
                        extension = target_path.suffix
                        counter = 1
                        while target_path.exists():
                            target_path = target_dir / f"{base_name}_{counter}{extension}"
                            counter += 1

                    try:
                        if self.dry_run:
                            print(f"  [WOULD MOVE] {source_path} -> {target_path}")
                        else:
                            target_dir.mkdir(parents=True, exist_ok=True)
                            shutil.move(str(source_path), str(target_path))
                            print(f"  [MOVED] {source_path} -> {target_path}")
                        moved_count += 1
                    except Exception as e:
                        print(f"  [ERROR] Failed to move {source_path}: {e}")
                        error_count += 1

        print(f"\nOrganization complete:")
        print(f"  Files processed: {moved_count}")
        print(f"  Errors: {error_count}")

        if self.dry_run:
            print("\nTo actually move files, run without --dry-run flag")


def main():
    parser = argparse.ArgumentParser(
        description='Organize files by type and last access date',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate a report only
  python file_organizer.py --scan ~/Downloads --report downloads_report.json

  # Preview organization (dry run)
  python file_organizer.py --scan ~/Downloads --organize ~/OrganizedFiles --dry-run

  # Actually organize files
  python file_organizer.py --scan ~/Downloads --organize ~/OrganizedFiles

  # Include hidden files
  python file_organizer.py --scan ~/Documents --report report.json --include-hidden
        """
    )

    parser.add_argument('--scan', required=True,
                       help='Directory to scan for files')
    parser.add_argument('--organize',
                       help='Output directory for organized files (optional)')
    parser.add_argument('--report', default='file_report.json',
                       help='Output file for JSON report (default: file_report.json)')
    parser.add_argument('--dry-run', action='store_true',
                       help='Preview changes without actually moving files')
    parser.add_argument('--include-hidden', action='store_true',
                       help='Include hidden files and directories')
    parser.add_argument('--no-summary', action='store_true',
                       help='Skip printing summary to console')

    args = parser.parse_args()

    try:
        # Initialize organizer
        organizer = FileOrganizer(
            scan_path=args.scan,
            output_path=args.organize,
            dry_run=args.dry_run or not args.organize,  # Force dry-run if no organize path
            exclude_hidden=not args.include_hidden
        )

        # Scan directory
        organizer.scan_directory()

        # Print summary
        if not args.no_summary:
            organizer.print_summary()

        # Generate report
        organizer.generate_report(args.report)

        # Organize files if requested
        if args.organize:
            organizer.organize_files()
        else:
            print("\nNote: Files were not moved. Use --organize to specify output directory.")

    except Exception as e:
        print(f"\nError: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
