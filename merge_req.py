##
# @file merge_req.py
# @Description A simple tool to merge multiple requirements and point out
# conflicts
# @author Vikas MK
# @version 1.0
# @date 2025-09-29



import argparse
import re
from collections import defaultdict

def parse_requirement(line):
    """Parses a requirement line and returns the package and version."""
    line = line.strip()
    if not line or line.startswith('#'):
        return None, None

    match = re.match(r'^([a-zA-Z0-9_.-]+)((?:[<>=!~]=?|==)?[a-zA-Z0-9_.-]+)?$', line)
    if match:
        package = match.group(1)
        version = match.group(2) if match.group(2) else None
        return package, version

    return line, None

def merge_requirements(file_paths, output_path):
    """
    Merges multiple requirements.txt files into a single file,
    flagging conflicts and sorting the requirements alphabetically.
    """
    merged_reqs = defaultdict(set)

    for file_path in file_paths:
        with open(file_path, 'r') as f:
            for line in f:
                package, version = parse_requirement(line)
                if package:
                    merged_reqs[package].add(version)

    with open(output_path, 'w') as f:
        for package in sorted(merged_reqs.keys()):
            versions = merged_reqs[package]
            if len(versions) > 1:
                version_strings = sorted([v for v in versions if v])
                if None in versions:
                    version_strings.append('unspecified')

                f.write(f'# CONFLICT: Found multiple versions for {package}: {" and ".join(version_strings)}\n')
                for version in sorted(versions, key=lambda v: v or ''):
                    if version:
                        f.write(f'# {package}{version}\n')
                    else:
                        f.write(f'# {package}\n')
            else:
                version = list(versions)[0]
                if version:
                    f.write(f'{package}{version}\n')
                else:
                    f.write(f'{package}\n')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Merge multiple requirements.txt files.')
    parser.add_argument('files', nargs='+', help='List of requirements.txt files to merge.')
    parser.add_argument('-o', '--output', default='merged_requirements.txt', help='Output file name.')
    args = parser.parse_args()

    merge_requirements(args.files, args.output)
    print(f"Successfully merged requirements into {args.output}")
